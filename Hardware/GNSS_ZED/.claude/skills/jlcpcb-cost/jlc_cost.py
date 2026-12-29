"""jlc_cost.py <board.kicad_pcb> [boards ...]: JLCPCB Standard PCBA fee estimate from the board.

Run with KiCad's python. Parts without an LCSC field are hand soldered and left out.
Fees from reference.md section 6.4 (checked 2026-12-05); parts, fab and shipping come from the live quote.
"""
import re, sys
import pcbnew

XRAY_LIBS = ('Package_DFN_QFN', 'Package_LGA', 'Package_CSP', 'Package_BGA')
XRAY_TIERS = [(10, 1.64), (50, 0.82), (200, 0.49), (500, 0.33), (1000, 0.25), (3000, 0.16), (99999, 0.082)]


def hidden_joints(fp):
    lib, name = fp.GetFPID().GetLibNickname().wx_str(), fp.GetFPID().GetLibItemName().wx_str()
    return lib in XRAY_LIBS or re.match(r'(QFN|DFN|LGA|BGA|WLCSP)', name) is not None


def fees(lines, joints, xray, sides, area, n):
    xn = xray * n
    smt = 0.0016 * joints * n
    return {
        'setup': 25.56 * sides,
        'stencil': 8.21 * sides,
        'loading': 1.53 * lines,
        'smt': smt,
        'xray': xn * next(r for top, r in XRAY_TIERS if xn <= top),  # whole count at its tier rate, unverified
        'packing': 0.50 + 0.00003 * area,
        'min_smt': max(0.0, 0.48 * n - smt),
        'confirm': 0.45,
    }


# check against the hand-computed estimate of 2026-12-05: 40 lines, 420 joints, 10 X-ray parts, both sides, 10 boards
assert abs(sum(fees(40, 420, 10, 2, 0, 10).values()) - 185.41) < 0.01

b = pcbnew.LoadBoard(sys.argv[1])
parts = [f for f in b.GetFootprints() if f.HasField('LCSC') and f.GetFieldText('LCSC')]
bottom = sorted(f.GetReference() for f in parts if f.IsFlipped())
lines = len({f.GetFieldText('LCSC') for f in parts})
joints = sum(1 for f in parts for p in f.Pads() if p.GetNumber() and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD)
xray = sorted(f.GetReference() for f in parts if hidden_joints(f))
bb = b.GetBoardEdgesBoundingBox()
w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
sides = 2 if bottom else 1

print('board %.1f x %.1f mm%s' % (w, h, ' (under 70x70: JLC adds rails or a panel)' if w < 70 or h < 70 else ''))
print('BOM lines %d, SMD joints %d, X-ray parts %d %s' % (lines, joints, len(xray), ' '.join(xray)))
print('assembled sides %d%s' % (sides, ', bottom: ' + ' '.join(bottom) if bottom else ''))
print('hand soldered (no LCSC):', ' '.join(sorted(f.GetReference() for f in b.GetFootprints() if f not in parts)))
for n in map(int, sys.argv[2:] or ['5', '10']):
    f = fees(lines, joints, len(xray), sides, w * h / 100, n)
    t = sum(f.values())
    print('%3d boards: $%.2f ($%.2f per board)  ' % (n, t, t / n) + '  '.join('%s %.2f' % kv for kv in f.items() if kv[1]))
