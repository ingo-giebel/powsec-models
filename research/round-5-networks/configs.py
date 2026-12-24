"""All configurations of stage 1, fixed in PROTOCOL.md. dev: where it is trained."""
CONFIGS = {
    # fallback of all networks: linear log regression on the 16 static inputs, least squares, no training
    "ols": dict(kind="none", untrained=True, dev="cpu", arch=0, twin=True),
    # 1 recurrent
    "gru-16": dict(kind="gru", hidden=16, width=16, dev="cpu", arch=1),
    "gru-64": dict(kind="gru", hidden=64, width=32, dev="cpu", arch=1),
    "lin-seq": dict(lr=1e-4, kind="flatseq", dev="cpu", arch=1, twin=True, wd=0.1),
    # 2 patch transformer
    "patch-60": dict(kind="patch", days=60, d=32, layers=2, width=32, dev="mps", arch=2, batch=64, max_epochs=30, patience=5),
    "patch-90": dict(kind="patch", days=90, d=48, layers=2, width=32, dev="mps", arch=2, batch=32, max_epochs=30, patience=5, E=3),
    "lin-patch": dict(lr=1e-4, kind="flathour", days=60, dev="cpu", arch=2, twin=True, wd=0.1),
    # 3 HAR-shaped convolution on 10-minute bars
    "harconv-1": dict(kind="harconv", C=1, width=0, dev="cpu", arch=3),
    "harconv-4": dict(kind="harconv", C=4, width=16, dev="cpu", arch=3),
    "harconv-8": dict(kind="harconv", C=8, width=32, dev="cpu", arch=3),
    "har10-ols": dict(kind="harconv", C=1, width=0, untrained=True, dev="cpu", arch=3, twin=True),
    # 4 residual MLP on several time scales
    "mlp-32": dict(kind="ms", width=32, blocks=2, dev="cpu", arch=4),
    "mlp-128": dict(kind="ms", width=128, blocks=3, dev="cpu", arch=4, lr=2e-4),
    "lin-ms": dict(lr=1e-4, kind="flatms", dev="cpu", arch=4, twin=True, wd=0.1),
    # 5 image network on 10-minute bars
    "img-s": dict(kind="image", chans=(4, 8, 16), width=16, dev="mps", arch=5, batch=128, max_epochs=40, patience=6),
    "img-m": dict(kind="image", chans=(12, 24, 48), width=32, dev="mps", arch=5, batch=64, max_epochs=40, patience=6, E=5),
    "lin-img": dict(lr=1e-4, kind="flatimg", dev="cpu", arch=5, twin=True, wd=0.1),
    # 6 level tracking (online level correction is applied to its forecasts afterwards)
    "level-32": dict(kind="level", width=32, blocks=1, dev="cpu", arch=6, half=730),
    "level-nonet": dict(kind="level", width=0, untrained=True, dev="cpu", arch=6, twin=True, half=730),
    # 7 gate over statistical models
    "gate-16": dict(kind="gate", width=16, penalty=0.02, dev="cpu", arch=7, lr=1e-3),
    "gate-const": dict(kind="gate", width=0, penalty=0.02, dev="cpu", arch=7, twin=True, lr=1e-2),
}
NETWORKS = [k for k, v in CONFIGS.items() if not v.get("twin") and v["arch"] in (1, 2, 3, 4, 5, 6)]
ARCH = {1: "recurrent (GRU)", 2: "patch transformer", 3: "HAR-shaped convolution", 4: "residual MLP, several scales",
        5: "image network", 6: "level tracking", 7: "gate over statistical models", 8: "large pooled network"}
# large versions for the pooled network (architecture 8); 3 members
LARGE = {
    1: dict(kind="gru", native=True, hidden=384, layers=2, width=128, lr=2e-4, batch=128, steps=30, max_epochs=20, patience=6, drop=0.2, wd=0.05),
    2: dict(kind="patch", days=60, d=192, layers=3, heads=8, width=128, lr=2e-4, batch=32, steps=25, max_epochs=12, patience=4, drop=0.2, wd=0.05),
    4: dict(kind="ms", width=640, blocks=4, lr=1e-4, batch=256, steps=30, max_epochs=20, patience=6, drop=0.2, wd=0.05),
}
YEARS = list(range(2017, 2027))
MASTER = 20261224
