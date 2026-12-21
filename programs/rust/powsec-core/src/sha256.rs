//! Pure safe-Rust FIPS 180-4 SHA-256 digest computation for raw artifact pin verification.
//!
//! All constants in this module are standardized FIPS 180-4 cryptographic round words and initial
//! chaining values, not configurable simulation tuning parameters.

/// FIPS 180-4 §5.3.3 initial hash values (`H^(0)`).
const INITIAL_STATE: [u32; 8] = [
    0x6a09_e667,
    0xbb67_ae85,
    0x3c6e_f372,
    0xa54f_f53a,
    0x510e_527f,
    0x9b05_688c,
    0x1f83_d9ab,
    0x5be0_cd19,
];

/// FIPS 180-4 §4.2.2 round constants (`K_0..K_63`).
const ROUND_CONSTANTS: [u32; 64] = [
    0x428a_2f98,
    0x7137_4491,
    0xb5c0_fbcf,
    0xe9b5_dba5,
    0x3956_c25b,
    0x59f1_11f1,
    0x923f_82a4,
    0xab1c_5ed5,
    0xd807_aa98,
    0x1283_5b01,
    0x2431_85be,
    0x550c_7dc3,
    0x72be_5d74,
    0x80de_b1fe,
    0x9bdc_06a7,
    0xc19b_f174,
    0xe49b_69c1,
    0xefbe_4786,
    0x0fc1_9dc6,
    0x240c_a1cc,
    0x2de9_2c6f,
    0x4a74_84aa,
    0x5cb0_a9dc,
    0x76f9_88da,
    0x983e_5152,
    0xa831_c66d,
    0xb003_27c8,
    0xbf59_7fc7,
    0xc6e0_0bf3,
    0xd5a7_9147,
    0x06ca_6351,
    0x1429_2967,
    0x27b7_0a85,
    0x2e1b_2138,
    0x4d2c_6dfc,
    0x5338_0d13,
    0x650a_7354,
    0x766a_0abb,
    0x81c2_c92e,
    0x9272_2c85,
    0xa2bf_e8a1,
    0xa81a_664b,
    0xc24b_8b70,
    0xc76c_51a3,
    0xd192_e819,
    0xd699_0624,
    0xf40e_3585,
    0x106a_a070,
    0x19a4_c116,
    0x1e37_6c08,
    0x2748_774c,
    0x34b0_bcb5,
    0x391c_0cb3,
    0x4ed8_aa4a,
    0x5b9c_ca4f,
    0x682e_6ff3,
    0x748f_82ee,
    0x78a5_636f,
    0x84c8_7814,
    0x8cc7_0208,
    0x90be_fffa,
    0xa450_6ceb,
    0xbef9_a3f7,
    0xc671_78f2,
];

const LOWER_HEX: [u8; 16] = *b"0123456789abcdef";

fn digest_to_hex(digest: [u8; 32]) -> String {
    let mut out = String::with_capacity(64);
    for byte in digest {
        let hi = usize::from(byte >> 4);
        let lo = usize::from(byte & 0x0f);
        out.push(char::from(LOWER_HEX.get(hi).copied().unwrap_or(b'0')));
        out.push(char::from(LOWER_HEX.get(lo).copied().unwrap_or(b'0')));
    }
    out
}

/// Stack-only incremental FIPS 180-4 SHA-256 hasher with zero heap allocation during updates.
///
/// Holds only the standardized FIPS 180-4 chaining words, a single 64-byte block buffer, and the
/// ingested byte count; there are no configurable parameters.
#[derive(Debug, Clone)]
pub struct Sha256Stream {
    state: [u32; 8],
    buffer: [u8; 64],
    buffered_len: usize,
    total_bytes: u128,
}

impl Default for Sha256Stream {
    fn default() -> Self {
        Self::new()
    }
}

impl Sha256Stream {
    /// Creates a new stream initialized with the FIPS 180-4 §5.3.3 initial hash values.
    #[must_use]
    pub const fn new() -> Self {
        Self {
            state: INITIAL_STATE,
            buffer: [0_u8; 64],
            buffered_len: 0,
            total_bytes: 0,
        }
    }

    /// Absorbs `bytes` into the running SHA-256 state without allocating on the heap.
    pub fn update(&mut self, mut bytes: &[u8]) {
        self.total_bytes = self.total_bytes.wrapping_add(bytes.len() as u128);
        if self.buffered_len != 0 {
            let needed = 64_usize.saturating_sub(self.buffered_len);
            let take = bytes.len().min(needed);
            if let Some(dst) = self
                .buffer
                .get_mut(self.buffered_len..self.buffered_len.saturating_add(take))
                && let Some(src) = bytes.get(..take)
            {
                dst.copy_from_slice(src);
            }
            self.buffered_len = self.buffered_len.saturating_add(take);
            bytes = bytes.get(take..).unwrap_or(&[]);
            if self.buffered_len == 64 {
                compress_block(&mut self.state, &self.buffer);
                self.buffered_len = 0;
            }
        }
        let (blocks, rem) = bytes.as_chunks::<64>();
        for block in blocks {
            compress_block(&mut self.state, block);
        }
        if !rem.is_empty() {
            if let Some(dst) = self.buffer.get_mut(..rem.len()) {
                dst.copy_from_slice(rem);
            }
            self.buffered_len = rem.len();
        }
    }

    /// Finalizes FIPS 180-4 padding and returns the 32-byte SHA-256 digest.
    #[must_use]
    pub fn finalize_bytes(mut self) -> [u8; 32] {
        let mut final_block = [0_u8; 64];
        if let Some(prefix) = final_block.get_mut(..self.buffered_len)
            && let Some(src) = self.buffer.get(..self.buffered_len)
        {
            prefix.copy_from_slice(src);
        }
        if let Some(pad_byte) = final_block.get_mut(self.buffered_len) {
            *pad_byte = 0x80;
        }

        let bit_len = self.total_bytes.wrapping_mul(8);
        let bit_len_u64 = u64::try_from(bit_len).unwrap_or(u64::MAX);
        let len_bytes = bit_len_u64.to_be_bytes();

        if self.buffered_len >= 56 {
            compress_block(&mut self.state, &final_block);
            final_block = [0_u8; 64];
        }
        if let Some(tail) = final_block.get_mut(56..64) {
            tail.copy_from_slice(&len_bytes);
        }
        compress_block(&mut self.state, &final_block);

        let mut digest = [0_u8; 32];
        for (idx, word) in self.state.iter().enumerate() {
            let offset = idx.saturating_mul(4);
            if let Some(slot) = digest.get_mut(offset..offset.saturating_add(4)) {
                slot.copy_from_slice(&word.to_be_bytes());
            }
        }
        digest
    }

    /// Finalizes FIPS 180-4 padding and returns the 64-character lowercase hexadecimal digest.
    #[must_use]
    pub fn finalize_hex(self) -> String {
        digest_to_hex(self.finalize_bytes())
    }
}

fn compress_block(state: &mut [u32; 8], block: &[u8; 64]) {
    let mut schedule = [0_u32; 64];
    for (idx, word) in schedule.iter_mut().take(16).enumerate() {
        let base = idx.saturating_mul(4);
        let b0 = block.get(base).copied().unwrap_or(0);
        let b1 = block.get(base.saturating_add(1)).copied().unwrap_or(0);
        let b2 = block.get(base.saturating_add(2)).copied().unwrap_or(0);
        let b3 = block.get(base.saturating_add(3)).copied().unwrap_or(0);
        *word = u32::from_be_bytes([b0, b1, b2, b3]);
    }
    for idx in 16_usize..64_usize {
        let w15 = schedule.get(idx.saturating_sub(15)).copied().unwrap_or(0);
        let w2 = schedule.get(idx.saturating_sub(2)).copied().unwrap_or(0);
        let w16 = schedule.get(idx.saturating_sub(16)).copied().unwrap_or(0);
        let w7 = schedule.get(idx.saturating_sub(7)).copied().unwrap_or(0);
        let s0 = w15.rotate_right(7) ^ w15.rotate_right(18) ^ (w15 >> 3);
        let s1 = w2.rotate_right(17) ^ w2.rotate_right(19) ^ (w2 >> 10);
        if let Some(slot) = schedule.get_mut(idx) {
            *slot = w16.wrapping_add(s0).wrapping_add(w7).wrapping_add(s1);
        }
    }

    let [mut a, mut b, mut c, mut d, mut e, mut f, mut g, mut h] = *state;
    for (&k_word, &w_word) in ROUND_CONSTANTS.iter().zip(schedule.iter()) {
        let sum1 = e.rotate_right(6) ^ e.rotate_right(11) ^ e.rotate_right(25);
        let ch = g ^ (e & (f ^ g));
        let temp1 = h
            .wrapping_add(sum1)
            .wrapping_add(ch)
            .wrapping_add(k_word)
            .wrapping_add(w_word);
        let sum0 = a.rotate_right(2) ^ a.rotate_right(13) ^ a.rotate_right(22);
        let maj = a ^ ((a ^ b) & (a ^ c));
        let temp2 = sum0.wrapping_add(maj);

        h = g;
        g = f;
        f = e;
        e = d.wrapping_add(temp1);
        d = c;
        c = b;
        b = a;
        a = temp1.wrapping_add(temp2);
    }

    state[0] = state[0].wrapping_add(a);
    state[1] = state[1].wrapping_add(b);
    state[2] = state[2].wrapping_add(c);
    state[3] = state[3].wrapping_add(d);
    state[4] = state[4].wrapping_add(e);
    state[5] = state[5].wrapping_add(f);
    state[6] = state[6].wrapping_add(g);
    state[7] = state[7].wrapping_add(h);
}

/// Computes the 32-byte FIPS 180-4 SHA-256 digest of `bytes`.
#[must_use]
pub fn sha256_bytes(bytes: &[u8]) -> [u8; 32] {
    let mut stream = Sha256Stream::new();
    stream.update(bytes);
    stream.finalize_bytes()
}

/// Computes the 64-character lowercase hexadecimal FIPS 180-4 SHA-256 digest of `bytes`.
#[must_use]
pub fn sha256_hex(bytes: &[u8]) -> String {
    digest_to_hex(sha256_bytes(bytes))
}

#[cfg(test)]
mod tests {
    use super::{Sha256Stream, sha256_bytes, sha256_hex};

    #[test]
    fn matches_nist_fips_180_4_vectors_and_block_boundaries() {
        assert_eq!(
            sha256_hex(b""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
        assert_eq!(
            sha256_hex(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
        assert_eq!(
            sha256_hex(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
            "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
        );
        // Exact 55-byte single-block upper boundary and 64-byte full-block boundary.
        let fifty_five = [b'a'; 55];
        assert_eq!(
            sha256_hex(&fifty_five),
            "9f4390f8d30c2dd92ec9f095b65e2b9ae9b0a925a5258e241c9f1e910f734318"
        );
        // Exact 56-byte two-block padding spillover boundary (`rem.len() >= 56`).
        let fifty_six = [b'a'; 56];
        assert_eq!(
            sha256_hex(&fifty_six),
            "b35439a4ac6f0948b6d6f9e3c6af0f5f590ce20f1bde7090ef7970686ec6738a"
        );
        let sixty_four = [b'a'; 64];
        assert_eq!(
            sha256_hex(&sixty_four),
            "ffe054fe7ae0cb6dc65c3af9b61d5209f439851db43d0ba5997337df154668eb"
        );
        assert_eq!(sha256_bytes(b"abc").len(), 32);
    }

    #[test]
    fn streaming_matches_single_shot_across_chunk_splits() {
        let payload: Vec<u8> = (0_usize..257)
            .map(|i| (i.wrapping_mul(37).wrapping_add(13) & 0xff) as u8)
            .collect();
        let lengths = [0, 1, 3, 55, 56, 63, 64, 65, 119, 120, 128, 257];
        let chunk_sizes = [1, 7, 55, 56, 64, 128];

        for &len in &lengths {
            let msg = &payload[..len];
            let expected_bytes = sha256_bytes(msg);
            let expected_hex = sha256_hex(msg);

            for &chunk in &chunk_sizes {
                let mut stream = Sha256Stream::default();
                for part in msg.chunks(chunk) {
                    stream.update(part);
                }
                assert_eq!(stream.clone().finalize_bytes(), expected_bytes);
                assert_eq!(stream.finalize_hex(), expected_hex);
            }

            // Asymmetric multi-block split crossing buffer refill and block boundaries.
            let mut asym = Sha256Stream::new();
            let mut cursor = 0_usize;
            for step in [0_usize, 5, 59, 64, 1, 55, 56, 17] {
                if cursor >= msg.len() {
                    break;
                }
                let end = cursor.saturating_add(step).min(msg.len());
                asym.update(&msg[cursor..end]);
                cursor = end;
            }
            if cursor < msg.len() {
                asym.update(&msg[cursor..]);
            }
            assert_eq!(asym.clone().finalize_bytes(), expected_bytes);
            assert_eq!(asym.finalize_hex(), expected_hex);
        }
    }
}
