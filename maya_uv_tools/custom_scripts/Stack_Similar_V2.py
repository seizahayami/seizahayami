import maya.cmds as cmds

def stack_to_last(tol=0.001):
    sel = cmds.ls(orderedSelection=True, flatten=True)
    if len(sel) < 2:
        return

    def shell(uv):
        obj = uv.split(".")[0]
        sid = cmds.polyEvaluate(uv, uvShellIds=True)[0]
        ids = cmds.polyEvaluate(obj, uvsInShell=sid)
        return ["%s.map[%d]" % (obj, i) for i in ids]

    src = shell(sel[0])
    dst = shell(sel[-1])

    # ターゲットの元UVを保存
    old = {u: cmds.polyEditUV(u, q=True) for u in dst}

    # Maya純正 Stack Similar
    cmds.polyUVStackSimilarShells(src + dst, tolerance=tol)

    # Stack後のターゲット → 元ターゲットへの変換を取得
    p = [(u, cmds.polyEditUV(u, q=True)) for u in dst]
    u0, c0 = p[0]

    for u1, c1 in p[1:]:
        z0, z1 = complex(*c0), complex(*c1)
        if abs(z1-z0) > 1e-8:
            o0, o1 = complex(*old[u0]), complex(*old[u1])
            a = (o1-o0)/(z1-z0)
            b = o0-a*z0
            break

    # スタック全体を最後に選んだシェル位置へ戻す
    for uv in set(src + dst):
        z = complex(*cmds.polyEditUV(uv, q=True))
        z = a*z + b
        cmds.polyEditUV(uv, relative=False, uValue=z.real, vValue=z.imag)

    cmds.select(src + dst)

stack_to_last()