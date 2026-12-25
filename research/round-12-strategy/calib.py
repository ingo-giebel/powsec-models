from build12 import *
def q(s): a, b = world(s); return [np.nanmean(b[0]), np.nanmean(b)]
if __name__ == "__main__":
    with ProcessPoolExecutor(12) as ex: z = np.array(list(ex.map(q, range(40))))
    print("market", z[:, 0].mean().round(3), np.quantile(z[:, 0], [.1, .5, .9]).round(2), "all", z[:, 1].mean().round(3))
