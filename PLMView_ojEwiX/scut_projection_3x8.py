"""用 3 条序列、8 个特征，核对 PLMView 在第一个节点的投影。

运行 python scut_projection_3x8.py，依赖 numpy 和 scikit-learn。
示例矩阵用整数方便手算。仅复现这一轮的投影和小样本切分。
原始代码见 https://gitlab.lcqb.upmc.fr/Vinh-Son/PLMView/tree/main/src
"""
import numpy as np
from sklearn.utils.extmath import randomized_svd


def main():
    np.set_printoptions(precision=6, suppress=True)
    # PLMV_compare.py 先放第一个 anchor 的 RBF、CS，再放第二个的 RBF、CS，以此类推。
    data = np.array([
        [1, 2, 3, 4, 5, 6, 7, 8],
        [2, 3, 4, 5, 6, 7, 8, 9],
        [3, 1, 5, 2, 7, 4, 9, 6],
    ], dtype=float)

    # PLMV_tree_SCUT.py 的 SpectralBiCoClustering，第 151–172 行。
    # 这个例子中所有元素都为正，行和与列和都大于零。
    row_diag = 1 / np.sqrt(data.sum(axis=1))
    col_diag = 1 / np.sqrt(data.sum(axis=0))
    an = row_diag[:, None] * data * col_diag
    U, S, Vt = randomized_svd(an, n_components=2, n_iter=5, random_state=42)
    v2, sigma2 = Vt[1], S[1]
    print("归一化矩阵 an", an, sep=chr(10))
    print("U, S, Vt 的形状", U.shape, S.shape, Vt.shape)
    print("方向 v2", v2, "奇异值", sigma2)
    print("沿 v2 的投影坐标", an @ v2)
    print("建树使用的 U 第二列", U[:, 1])
    np.testing.assert_allclose(an @ v2 / sigma2, U[:, 1], atol=1e-12)

    # PLMV_tree_SCUT.py 第 179、224–228、431 行。默认 3 < 64，取最大间隙中点。
    ordered = np.sort(U[:, 1])
    i = np.argmax(np.diff(ordered))
    th = (ordered[i] + ordered[i + 1]) / 2
    print("切分阈值", th)

    # PLMV_infer.py 第 34–49 行。把建树的三行逐条送回同一个节点，验证两套算法。
    for i, rep in enumerate(data):
        rd = 1 / np.sqrt(rep.sum())
        rep_n = rd * rep * col_diag
        products = v2 * rep_n
        coordinate = (products / sigma2).sum()
        val = coordinate - th
        np.testing.assert_allclose(coordinate, U[i, 1], atol=1e-12)
        print(f"P{i + 1} 的 8 个乘积", products)
        print(f"点积 {products.sum():+.6f}，除以奇异值 {coordinate:+.6f}，"
              f"减去阈值 {val:+.6f}，进入{'左' if val < 0 else '右'}子树")


if __name__ == "__main__":
    main()
