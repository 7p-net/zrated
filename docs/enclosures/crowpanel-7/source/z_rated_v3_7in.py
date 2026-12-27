#!/usr/bin/env python3
"""
Z-RATED v3 (7") - 7.0" CrowPanel Advanced ESP32-P4 (DHE04107D) enclosure: ONE-PIECE FRONT SHELL + LAPPED BACK COVER (clamshell).
  shell : solid 3.0 bezel + walls, open at the back, prints FACE-DOWN
  cover : tray with a 3.5 floor, full-thickness lower walls and an 8 mm lap that wraps the shell; prints FLOOR-DOWN
  join  : M3x6 screws from the TOP and BOTTOM edges, through the cover lap, into heat inserts in columns inside the shell
  board : clamped between the bezel (on the glass) and 4 foam-padded posts in the cover - no clips
  stand : scaled copy of the reference stand, screws through the blade into inserts in the cover floor
Housing frame: X across the screen, u up the screen, w out of the screen (w = 0 is the PCB back plane).
Run: python z_rated_v3.py  -> STLs in ./out, in print orientation
"""
import math, os
import cadquery as cq
from cadquery import Workplane as WP, Vector


# =============================================================================
#  PARAMETERS (edit here)
# =============================================================================
# ---- display module: Elecrow ESP32-P4-7_0-inch-20251229.stp + Eagle V1.3/V2.0 .brd (identical outline) -----
# NOT yet confirmed on a print.  Assumes the NO-CAMERA variant (the camera module sticks out 16.8 mm below the board).
PCB_W, PCB_H, PCB_T = 176.9, 104.0, 1.7
GLASS_W, GLASS_H    = 164.9, 100.0
GLASS_FRONT         = 7.7          # PCB back to front of glass
HOLE_DX, HOLE_DU    = 85.45, 49.0  # M3 hole centres from board centre (3.0 mm in from each edge)
COMP_MAX_H          = 8.1          # tallest part on the back
XH_POS              = (-84.0, -27.4)  # XH2.54-4P (UART3-IN), approximate - informational only
ACTIVE_X, ACTIVE_U  = (-78.83, 75.38), (-40.80, 45.50)    # LCD active area (lit pixels), board frame.
# U WAS FLIPPED IN THE FIRST PRINT: Elecrow's STEP has the LCD module upside-down vs the real board (flex tail at the top in the
# STEP, at the bottom on the real unit).  Corrected 2026-12-10 from photos of the real 7" board: black glass margin is ~4-5 mm at the
# TOP and ~9 mm at the BOTTOM.  STEP-flipped value is 45.12 at the top; the photo reads up to ~45.9, so 45.5 covers both.
# ---- cavity (board + margin) - fit-critical, same numbers as before ---------------------------------------
CAV_X0, CAV_X1 = -90.05, 89.15    # left = USB-C tip (x=-89.5) + 0.55, right = PCB edge + 0.7 (same rule as the 10.1)
CAV_HALF_W   = (CAV_X1 - CAV_X0) / 2
CAV_XC       = (CAV_X1 + CAV_X0) / 2
TOP_GAP = BOTTOM_GAP = 3.0
R_CAV, R_OUT = 8.0, 10.0
CAV_BOT      = -(PCB_H / 2 + BOTTOM_GAP)
CAV_TOP_E    = PCB_H / 2 + TOP_GAP
# ---- shell (front) -----------------------------------------------------------------------------------------
FACE_GAP     = 0.0             # bezel underside vs glass front. 0 = touching; NEGATIVE = interference (presses the glass)
BEZEL_T      = 3.0
W_BZ         = GLASS_FRONT + FACE_GAP      # 8.5 bezel underside
W_FRONT      = W_BZ + BEZEL_T              # 11.5 visible face
FRONT_I0, FRONT_R, REAR_R = 1.2, 2.3, 0.5  # front edge: flat margin, 45-deg lead-in radius (zero overhang face-down), rear round
WINDOW_MARGIN = 0.8
WINDOW_R, WINDOW_CH = 3.0, 1.0
WINDOW_W = ACTIVE_X[1] - ACTIVE_X[0] + 2 * WINDOW_MARGIN
WINDOW_H = ACTIVE_U[1] - ACTIVE_U[0] + 2 * WINDOW_MARGIN
WINDOW_DX = (ACTIVE_X[0] + ACTIVE_X[1]) / 2
WINDOW_DU = (ACTIVE_U[0] + ACTIVE_U[1]) / 2
# ---- walls and the lap joint ---------------------------------------------------------------------------------
SIDE_WALL    = 3.2             # left/right walls (bed is no limit here: 179.2 + 6.4 = 185.6 mm)
TB_WALL      = 8.0             # top/bottom walls.  8 (10.1 used 7) so the stand inserts can sit inside the bottom wall with 2 mm of plastic each side
W_J          = -4.0            # shell's inner half-lap ends here (rear face)
W_LAP        = 4.0             # shell's rabbet shoulder; cover lap reaches up to here
AX_CLR       = 0.1             # axial gap at both shoulders
LAP_CLR      = 0.2             # radial gap between shell rabbet and cover lap
SIDE_LAP     = 1.6             # removed from the shell's outer side wall in the rabbet zone (shell keeps 1.6)
TB_LAP       = 3.5             # removed from the shell's outer top/bottom wall in the rabbet zone (shell keeps 3.5)
OUT_HALF_W   = CAV_HALF_W + SIDE_WALL
OUT_TOP      = CAV_TOP_E + TB_WALL
OUT_BOT      = CAV_BOT - TB_WALL
# ---- edge screws: M3x6 through the cover lap into inserts in shell columns ----------------------------------
INSERT_D     = 4.0             # heat-set insert bore. WAS 4.2 and the insert fell straight through. Typical M3 insert OD ~4.6; tune with a test coupon
INSERT_L_STAND = 5.7           # insert length for the stand bores (back of the cover)
INSERT_L_EDGE  = 4.0           # insert length for the edge-screw columns (6.0 mm columns cannot take a 5.7)
INSERT_RELIEF  = 0.5           # bore depth beyond the insert length (room for displaced plastic)
INSERT_VENT_D  = 1.6           # small relief hole through the solid skin at the bottom of each bore (air + plastic escape; skin is still a hard stop)
SCREW_X      = (-65.0, -30.0, 30.0, 65.0)   # same x on the top and the bottom edge
SCREW_CLEAR  = 3.4
SCREW_CB_D, SCREW_CB_DEPTH = 6.4, 1.2        # pan-head counterbore in the cover lap's outer face
COL_W, COL_U_IN = 9.0, 54.0    # column width (x) and how far it reaches into the board gap (PCB edge is at 52.0, cavity wall at 55.0)
# ---- cover ---------------------------------------------------------------------------------------------------
STANDOFF_CLR  = 0.4            # tallest component to the cover floor
CHASSIS_FLOOR_T = 3.5          # cover floor (was 2.6)
W_FLOOR_IN   = -(COMP_MAX_H + STANDOFF_CLR)       # -8.5
W_FLOOR_OUT  = W_FLOOR_IN - CHASSIS_FLOOR_T       # -12.0
BOSS_D, PILOT_D = 7.4, 2.8
POST_FOAM_T  = 1.0             # self-adhesive foam pad on each post (compresses ~0.3): clamps the board against the bezel
POST_TOP     = -0.7            # post top face.  Pad 1.0 -> 0.3 mm squeezed at nominal when the joint is seated (the 10.1 value of -1.0 left ~0 preload on paper)
POST_GLASS_CLR = 0.5
# ---- speakers / vents / port ---------------------------------------------------------------------------------
SPK_X, SPK_U = (-66.45, 66.45), 3.5      # speaker footprint centres from the STEP
GRATE_OVAL, GRATE_SLOTS, GRATE_W, GRATE_PITCH = (13.0, 21.0), 5, 1.8, 2.8
VENTS = True
VENTS_LEFT = False             # False = no vents on the left (UART port) wall; True = vents there too, kept clear of the port
VENT_PORT_MARGIN = 3.0         # keep-out around the UART port cut-out (u direction) on the left wall
VENT_N, VENT_W, VENT_L, VENT_PITCH, VENT_WC = 10, 2.0, 3.2, 6.0, -6.3   # in the cover's full-thickness wall band (w -8.5 .. -4.1)
PORT, PORT_SIZE, PORT_CENTRE, PORT_R = True, (13.0, 7.5), (10.45, -1.1), 1.5
# ---- wordmark (top edge, on the cover lap) -------------------------------------------------------------------
TEXT, FONT, FONT_KIND = "Z.RATED", "Poppins", "bold"
TEXT_H, TEXT_RAISE, TEXT_TRACK = 4.2, 0.6, 2.8
TEXT_POS_TOP  = (CAV_XC, 0.0)
# ---- stand: the reference stand profile -----------------------------------------------------------------------
# STAND_SCALE is deliberately NOT 2*OUT_HALF_W/REF_CHASSIS_W (=1.06 for the 7"): that would make the fins ~26 mm tall and ~3 mm thick, too small for the
# USB-C jack housing.  1.463 is the 10.1 value, so the jack/housing/void geometry carries over unchanged.  Only the LENGTH is reduced.
STAND_SCALE   = 1.463
OUT_HALF_W_CHASSIS, OUT_TOP_CHASSIS, OUT_BOT_CHASSIS = OUT_HALF_W, OUT_TOP, OUT_BOT   # names the stand code uses
TILT_DEG      = 19.95
REF_CHASSIS_W = 174.79
WEDGE_SCALE   = STAND_SCALE
RIB_T         = 5.5            # fin thickness (was 4.4 with three fins); also the jack fin's wall. The blade stays 4.4 so the M3x10 stand screws keep their insert engagement
REF_BASE_T, REF_BASE_D, REF_BASE_L, REF_BASE_R = 4.0, 82.0, 180.79, 8.0   # base depth 82 leaves a ~12 mm flat strip behind the rib tips for the logo
REF_TOE, REF_APEX_DY, REF_APEX_H = 30.0, 7.5, 20.67
REF_SHOULDER_DY, REF_SHOULDER_H, REF_RIB_END_DY = 11.2, 19.2, 43.9
REF_BLADE_T, REF_RIB_T = 3.0, 3.0
REF_RIB_OFFS  = (-57.9, 0.0, 57.9)
BASE_T        = 6.0            # exact multiple of the layer height (30 x 0.2) so the top surface lands on a full layer
HOUSING_LOW   = BASE_T
STAND_LONG    = 165.0
STAND_BLADE_L = STAND_LONG - 10.0
STAND_HOLE_X  = 72.0            # (unused now - see WEDGE_SCREW_X)
WEDGE_LONG    = STAND_LONG
RIB_X         = (-44.0, 44.0)   # fins pulled in so the USB-C plug (about 35-40 mm long past the fin face) stays inside the chassis outline
WEDGE_SCREW_X = (-64.45, 59.45)   # the two gaps between the tall parts on the board's bottom edge (parts at x -74.6..-69.8, -59.1..-54.3 and 42.5..54.5, 64.4..76.5); bosses clear them by >=0.8 mm
STAND_SCREW_U = -47.0          # screw axis height up the panel.  The 10.1 used chassis-bottom + 15; at +4 the head sat ON the base and no driver could reach it
# ---- wordmark on the stand base (raised, on the flat strip behind the rib tips, reads correctly from the BACK)
BASE_TEXT, BASE_TEXT_H, BASE_TEXT_RAISE, BASE_TEXT_TRACK = True, 5.0, 0.6, 3.2
STAND_BOSS = True                          # boss on the cover floor around each stand insert: floor 3.5 + 3.6 = 7.1 mm of bore for a 5.7 mm insert
STAND_BOSS_D, STAND_BOSS_H = 8.4, 3.6      # 8.4 (10.1: 10) so it fits the 10 mm gaps between the tall bottom-edge parts
BLADE_GAP     = 0.2
HOLE_D        = 3.4
STAND_TOE_PROUD = 3.0          # base sticks out this far in front of the enclosure's front-bottom corner (mm)
# ---- USB-C power jack (same panel-mount socket as the 1.0 print: flange 13.8, thread ~10.5, body 9.2, 16 mm long behind the flange)
# The barrel passes horizontally (along x) through a hole in the LEFT gusset fin; flange on the fin's outer (left) face, nut + body on the inside.
JACK_HOLE_D     = 10.6         # round hole for the jack's thread (1.0 value) -- MEASURE YOUR JACK and edit
JACK_FLANGE_D   = 13.8         # flange diameter (used for the clearance check only)
JACK_BODY_LEN   = 16.0         # body + nut length behind the fin (clearance check only)
JACK_FIN        = 0            # which fin: index into RIB_X (0 = left fin, 1 = centre, 2 = right)
JACK_Y          = 19.0         # world y of the jack axis (fin / housing must be tall enough above it)
JACK_AXIS_Z     = 13.0         # jack axis height above the desk (flange 13.8 -> spans 6.1..19.9)
# ---- hollow wiring housing: the left fin is widened (inboard) into a box that hides the jack body + wires; a lid closes its rear face
VOID_W          = 18.5         # inner width of the wiring void (x)
HOUSING_X1      = RIB_X[JACK_FIN] + RIB_T / 2 + VOID_W + 5.0   # right face of the housing (left face = left fin's outer face)
HOUSING_WALL_R  = 5.0          # right wall thickness (left wall = fin thickness)
HOUSING_Y_REAR  = 31.0         # vertical rear face of the housing
CAVITY_Y_END    = 28.5         # cavity ends here (3 mm rear wall behind it)
HOUSING_CEIL_Z  = 22.0
CEIL_CHAMFER_R  = 7.0          # 45-degree chamfer where the void ceiling meets the RIGHT wall (wiring side): the flat ceiling is then ~9.5 mm wide instead of 18.5 -> short, safe bridge
CEIL_CHAMFER_L  = 2.0          # small one on the jack side (kept below the nut's top edge at z ~19.5)         # flat ceiling of the cavity (bridge across ~18.5 mm)
# ---- access + wire route: a SQUARE hole through the blade (the slanted wall that carries the chassis) into the void, and a smaller ROUND hole in the
# back of the chassis (cover floor) on the same axis.  With the chassis bolted on, the cover floor closes the square hole completely.
WIRE_X            = ((RIB_X[JACK_FIN] + RIB_T / 2) + (HOUSING_X1 - HOUSING_WALL_R)) / 2.0   # centre of the void
WIRE_U            = -53.5        # housing u of both hole axes (in the 3 mm gap below the PCB's bottom edge at u=-52.0)
SQ_HOLE           = (16.0, 14.0) # square hole through the blade: (x, along-the-blade) -- room for fingers / pliers / nut driver to reach the nut
CHASSIS_WIRE_D    = 6.0          # smaller round hole through the cover floor on the same axis: the wires go through here into the panel
RUBBER_D, RUBBER_DEPTH = 10.0, 1.2
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# =============================================================================
#  generic helpers
# =============================================================================
def rrect_wire(cx, cy, W, H, R, z):
    f = cq.Sketch().rect(W, H).vertices().fillet(R)._faces.Faces()[0]
    return f.outerWire().translate(Vector(cx, cy, z))

def rrect_prism(cx, cy, W, H, R, z0, z1):
    lo, hi = min(z0, z1), max(z0, z1)
    return (WP("XY").workplane(offset=lo).center(cx, cy).rect(W, H).extrude(hi - lo)
            .edges("|Z").fillet(min(R, min(W, H) / 2 - 0.01)))

def cyl(x, y, z0, z1, d):
    lo, hi = min(z0, z1), max(z0, z1)
    return WP("XY").workplane(offset=lo).center(x, y).circle(d / 2).extrude(hi - lo)

def box(x0, x1, y0, y1, z0, z1):
    return WP("XY").box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), centered=False).translate(
        (min(x0, x1), min(y0, y1), min(z0, z1)))

def wp_of(solid):
    return WP("XY").newObject([solid])

def cyl_along_y(x, w, y0, y1, d):
    lo, hi = min(y0, y1), max(y0, y1)
    return WP("XZ").workplane(offset=-hi).center(x, w).circle(d / 2).extrude(hi - lo)

def slot_cut_y(x, w, y_a, y_b, length_w, width_x):
    lo, hi = min(y_a, y_b), max(y_a, y_b)
    return WP("XZ").workplane(offset=-hi).center(x, w).slot2D(length_w, width_x, 90).extrude(hi - lo)

def edge_profile(front_i0, front_r, depth, rear_r):
    """45-deg lead-in -> tangent arc -> straight wall -> small rear round.  Front-face-down print = zero overhang."""
    pts = []
    R = front_r
    z_e = front_i0 + 0.41421356 * R
    pts += [(0.0, front_i0), (z_e - 0.70710678 * R, 0.29289322 * R)]
    N = 24
    for i in range(1, N + 1):
        th = math.radians(225.0 - 45.0 * i / N)
        pts.append((z_e + R * math.sin(th), R + R * math.cos(th)))
    z_r0 = depth - rear_r
    pts.append((z_r0, 0.0))
    M = 12
    for i in range(1, M + 1):
        th = math.radians(90.0 * i / M)
        pts.append((z_r0 + rear_r * math.sin(th), rear_r - rear_r * math.cos(th)))
    return pts

def loft_shell(pts, w0, out_half_w, out_top, out_bot, r_out, xc=CAV_XC):
    ymid, H = (out_top + out_bot) / 2, out_top - out_bot
    wires = [rrect_wire(xc, ymid, 2 * out_half_w - 2 * d, H - 2 * d, r_out - d, w0 - z) for z, d in pts]
    return wp_of(cq.Solid.makeLoft(wires, True))

def tf_world(shape, u0, w0, zref):
    sh = shape.translate(Vector(0, -u0, -w0))
    sh = sh.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90.0 - TILT_DEG)
    return sh.translate(Vector(0, 0, zref))


# =============================================================================
#  SHELL (front) - solid bezel + walls, open at the back, prints face-down
# =============================================================================
HW_R   = OUT_HALF_W - SIDE_LAP          # rabbet envelope (shell's outer surface in the lap zone)
TOP_R  = OUT_TOP - TB_LAP
BOT_R  = OUT_BOT + TB_LAP
H_OUT  = OUT_TOP - OUT_BOT
YMID   = (OUT_TOP + OUT_BOT) / 2

def _rabbet_env(grow=0.0, z0=0.0, z1=0.0):
    return rrect_prism(CAV_XC, (TOP_R + BOT_R) / 2, 2 * (HW_R + grow), (TOP_R - BOT_R) + 2 * grow, R_CAV, z0, z1)

def _outer_env(grow, z0, z1):
    return rrect_prism(CAV_XC, YMID, 2 * (OUT_HALF_W + grow), H_OUT + 2 * grow, R_OUT + grow, z0, z1)

def build_shell():
    pts = edge_profile(FRONT_I0, FRONT_R, W_FRONT - W_J, REAR_R)
    shell = loft_shell(pts, W_FRONT, OUT_HALF_W, OUT_TOP, OUT_BOT, R_OUT)
    shell = shell.cut(rrect_prism(CAV_XC, (CAV_TOP_E + CAV_BOT) / 2, 2 * CAV_HALF_W, CAV_TOP_E - CAV_BOT, R_CAV, W_J - 1.0, W_BZ))
    # rabbet: remove the outer half of the wall for w < W_LAP
    shell = shell.cut(_outer_env(1.0, W_J - 1.0, W_LAP).cut(_rabbet_env(0.0, W_J - 1.0, W_LAP)))
    # insert columns: boxes reaching into the 3mm board gap (stop at u = +-74.0, PCB edge 73.5), through the inner half-lap
    for x in SCREW_X:
        for sg in (1.0, -1.0):
            u0, u1 = sorted((sg * COL_U_IN, sg * (TOP_R - 0.3)))
            shell = shell.union(box(x - COL_W / 2, x + COL_W / 2, u0, u1, W_J, W_LAP))
            bore_end = TOP_R - (INSERT_L_EDGE + INSERT_RELIEF)            # blind bore: ends here, solid skin below it
            y0, y1 = sorted((sg * (TOP_R + 0.5), sg * bore_end))
            shell = shell.cut(cyl_along_y(x, 0.0, y0, y1, INSERT_D))
            y0, y1 = sorted((sg * (bore_end + 0.1), sg * (COL_U_IN - 0.3)))
            shell = shell.cut(cyl_along_y(x, 0.0, y0, y1, INSERT_VENT_D))
    # window + chamfered visible edge
    shell = shell.cut(rrect_prism(WINDOW_DX, WINDOW_DU, WINDOW_W, WINDOW_H, WINDOW_R, W_BZ - 1, W_FRONT + 1))
    ch = cq.Solid.makeLoft([rrect_wire(WINDOW_DX, WINDOW_DU, WINDOW_W, WINDOW_H, WINDOW_R, W_FRONT - WINDOW_CH),
                            rrect_wire(WINDOW_DX, WINDOW_DU, WINDOW_W + 2 * (WINDOW_CH + 0.01), WINDOW_H + 2 * (WINDOW_CH + 0.01),
                                       WINDOW_R + WINDOW_CH + 0.01, W_FRONT + 0.01)], True)
    shell = shell.cut(wp_of(ch))
    return _side_cuts(shell, shell_part=True)

def _side_cuts(part, shell_part):
    """UART0 port through the left wall (cut in BOTH parts so the hole is continuous across the seam)"""
    if PORT:
        du, dw = PORT_SIZE
        cutter = (WP("YZ").workplane(offset=CAV_XC - OUT_HALF_W - 2.0).center(PORT_CENTRE[0], PORT_CENTRE[1]).rect(du, dw).extrude(8.0))
        part = part.cut(cutter.edges("|X").fillet(PORT_R))
    return part

# =============================================================================
#  COVER (back) - tray with a lap wrapping the shell, floor on the bed
# =============================================================================
def build_cover():
    w_sh = W_J - AX_CLR                    # cover's full-thickness wall ends here (shoulder)
    w_top = W_LAP - AX_CLR                 # cover lap's top
    cover = _outer_env(0.0, W_FLOOR_OUT, w_top)
    cover = cover.cut(rrect_prism(CAV_XC, (CAV_TOP_E + CAV_BOT) / 2, 2 * CAV_HALF_W, CAV_TOP_E - CAV_BOT, R_CAV, W_FLOOR_IN, w_sh))
    cover = cover.cut(_rabbet_env(LAP_CLR, w_sh, w_top + 1.0))
    # board posts: rise from the floor to POST_TOP, D-shaped so they clear the glass edge
    for sx in (-1, 1):
        for sy in (-1, 1):
            hx, hy = sx * HOLE_DX, sy * HOLE_DU
            post = cyl(hx, hy, W_FLOOR_IN - 0.3, POST_TOP, BOSS_D)
            lo, hi = ((GLASS_W / 2 + POST_GLASS_CLR), CAV_X1 + 1.0) if sx > 0 else (CAV_X0 - 1.0, -(GLASS_W / 2 + POST_GLASS_CLR))
            post = post.intersect(box(lo, hi, hy - 6, hy + 6, W_FLOOR_IN - 0.4, 0.2))
            # never poke past the cavity outline (its R8 corner) - that is the SHELL's corner wall, a different part
            post = post.intersect(rrect_prism(CAV_XC, (CAV_TOP_E + CAV_BOT) / 2, 2 * CAV_HALF_W - 0.4, CAV_TOP_E - CAV_BOT - 0.4, R_CAV - 0.2, W_FLOOR_IN - 0.5, 0.5))
            cover = cover.union(post)
    # edge screw holes through the lap (clearance + counterbore)
    for x in SCREW_X:
        for sg in (1.0, -1.0):
            y0, y1 = sorted((sg * (TOP_R - 0.5), sg * (OUT_TOP + 0.5)))
            cover = cover.cut(cyl_along_y(x, 0.0, y0, y1, SCREW_CLEAR))
            y0, y1 = sorted((sg * (OUT_TOP - SCREW_CB_DEPTH), sg * (OUT_TOP + 0.5)))
            cover = cover.cut(cyl_along_y(x, 0.0, y0, y1, SCREW_CB_D))
    # speaker grates in the floor
    ga, gb = GRATE_OVAL[0] / 2, GRATE_OVAL[1] / 2
    for xs in SPK_X:
        for i in range(GRATE_SLOTS):
            dx = (i - (GRATE_SLOTS - 1) / 2) * GRATE_PITCH
            L = 2 * gb * math.sqrt(max(0.0, 1 - (dx / ga) ** 2))
            if L > GRATE_W + 1.0:
                cover = cover.cut(WP("XY").workplane(offset=W_FLOOR_OUT - 1.0).center(xs + dx, SPK_U).slot2D(L, GRATE_W, 90).extrude(CHASSIS_FLOOR_T + 2.0))
    # vents through both side walls' full-thickness band
    if VENTS:
        for i in range(VENT_N):
            u = (i - (VENT_N - 1) / 2) * VENT_PITCH
            for xo in (CAV_XC + OUT_HALF_W, CAV_XC - OUT_HALF_W):
                # the UART port is on the LEFT wall: no vent within VENT_PORT_MARGIN of its cut-out (they used to merge into it)
                if xo < CAV_XC and not VENTS_LEFT:          # left wall (UART port side): no vents at all
                    continue
                if PORT and xo < CAV_XC and abs(u - PORT_CENTRE[0]) < PORT_SIZE[0] / 2 + VENT_PORT_MARGIN + VENT_W / 2:
                    continue
                x0 = xo - SIDE_WALL - 1.0 if xo > CAV_XC else xo - 1.0
                cover = cover.cut(WP("YZ").workplane(offset=x0).center(u, VENT_WC).slot2D(VENT_L, VENT_W, 90).extrude(SIDE_WALL + 2.0))
    # stand mounting: inserts in the BACK face, bore runs through floor + inside boss
    for xc in WEDGE_SCREW_X:
        if STAND_BOSS:
            cover = cover.union(cyl(xc, STAND_SCREW_U, W_FLOOR_IN - 0.2, W_FLOOR_IN + STAND_BOSS_H, STAND_BOSS_D))
        bore_end = W_FLOOR_OUT + INSERT_L_STAND + INSERT_RELIEF                      # blind bore from the back face
        cover = cover.cut(cyl(xc, STAND_SCREW_U, W_FLOOR_OUT - 0.5, bore_end, INSERT_D))
        vent_top = (W_FLOOR_IN + STAND_BOSS_H + 0.5) if STAND_BOSS else (w_sh + 0.5)     # vent runs out through the top of the wall (no 0.3 mm skin)
        cover = cover.cut(cyl(xc, STAND_SCREW_U, bore_end - 0.1, vent_top, INSERT_VENT_D))
    cover = cover.cut(cyl(WIRE_X, WIRE_U, W_FLOOR_OUT - 0.5, W_FLOOR_IN + 0.5, CHASSIS_WIRE_D))   # round wire hole in the back of the chassis (matches the stand's square hole)
    cover = _side_cuts(cover, shell_part=False)
    return cover.union(wordmark_on_wall())

def build_chassis():          # name the stand code expects: the part that carries the stand
    return build_cover()

FONT_PATH = next((p for p in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
                              os.path.expanduser("~/Library/Fonts/Poppins-Bold.ttf"),
                              "C:/Windows/Fonts/Poppins-Bold.ttf") if os.path.exists(p)), None)

def wordmark_on_wall():
    """raised wordmark on the chassis's TOP WALL, reading left-to-right across the screen, letter tops toward the back
    of the housing (so it reads correctly looking down at the top edge from the front).  Custom plane: local x -> +X,
    local y -> -W (yDir = normal x xDir = (0,0,-1)), extrude -> +U.  Proper rotation (det +1), not a mirror.
    It sits at w <= ~0.7, i.e. below the facade skirt's rear edge (w = SKIRT_BACK_W), so the facade never touches it,
    and it prints as a 0.6mm relief on a vertical wall of the floor-down chassis."""
    fp = FONT_PATH
    pl = cq.Plane(origin=(0, 0, 0), xDir=(1, 0, 0), normal=(0, 1, 0))
    def glyph(ch, size):
        kw = dict(fontPath=fp) if fp else dict(font=FONT)
        return WP(pl).text(ch, size, TEXT_RAISE + 0.1, kind=FONT_KIND, halign="left", valign="bottom", combine=False, **kw)
    probe = glyph("Z", 10.0).val().BoundingBox()
    size = 10.0 * TEXT_H / (probe.zmax - probe.zmin)
    items, x_cursor = [], 0.0
    for ch in TEXT:
        g = glyph(ch, size).val()
        bb = g.BoundingBox()
        items.append((g, x_cursor - bb.xmin, bb.zmax))
        x_cursor += (bb.xmax - bb.xmin) + TEXT_TRACK
    total = x_cursor - TEXT_TRACK
    x_c, du = TEXT_POS_TOP
    w_top = (W_FLOOR_OUT + W_BZ) / 2.0 + TEXT_H / 2.0    # glyph tops point to -w, so the baseline is the larger w
    out = None
    for g, dx, zmax in items:
        g = g.translate(Vector(x_c - total / 2.0 + dx, OUT_TOP + du - 0.1, w_top - zmax))
        out = wp_of(g) if out is None else out.union(wp_of(g))
    return out


U_REF = OUT_BOT_CHASSIS

def _zref():
    lo = min(tf_world(build_cover().val(), U_REF, W_FLOOR_OUT, 0.0).BoundingBox().zmin,
             tf_world(build_shell().val(), U_REF, W_FLOOR_OUT, 0.0).BoundingBox().zmin)
    return HOUSING_LOW - lo

def base_wordmark(zb, y_c):
    """raised wordmark on the base top, upright for a viewer standing BEHIND the stand (rotated 180 deg about z)"""
    pl = cq.Plane(origin=(0, 0, 0), xDir=(1, 0, 0), normal=(0, 0, 1))
    kw = dict(fontPath=FONT_PATH) if FONT_PATH else dict(font=FONT)
    def glyph(ch, size):
        return WP(pl).text(ch, size, BASE_TEXT_RAISE + 0.2, kind=FONT_KIND, halign="left", valign="bottom", combine=False, **kw)
    pb = glyph("Z", 10.0).val().BoundingBox()
    size = 10.0 * BASE_TEXT_H / (pb.ymax - pb.ymin)
    out, xc = None, 0.0
    for ch in TEXT:
        g = glyph(ch, size).val(); bb = g.BoundingBox()
        g = g.translate(Vector(xc - bb.xmin, -bb.ymin, 0))
        xc += (bb.xmax - bb.xmin) + BASE_TEXT_TRACK
        out = wp_of(g) if out is None else out.union(wp_of(g))
    total = xc - BASE_TEXT_TRACK
    sh = out.val().translate(Vector(-total / 2.0, -BASE_TEXT_H / 2.0, 0))
    sh = sh.rotate(Vector(0, 0, 0), Vector(0, 0, 1), 180.0)
    return sh.translate(Vector(0, y_c, zb - 0.2))

def build_stand_final():
    """Scaled copy of the reference stand: base plate + thin raked blade + 3 triangular gusset ribs.
    Built in WORLD coordinates (base on z=0, x along the length, -y toward the viewer).  The blade's front face is
    placed ON the panel's real back plane (found by pushing housing points through tf_world), so panel and stand
    mate by construction instead of by assumed numbers."""
    S = WEDGE_SCALE
    zref = _zref()
    tan_t, cos_t = math.tan(math.radians(TILT_DEG)), math.cos(math.radians(TILT_DEG))
    zb = BASE_T
    # blade foot: where the panel's back plane (y=0 at z=zref, leaning tan_t per unit height) reaches the base top
    y_f = (zb - zref) * tan_t + BLADE_GAP / cos_t
    # ---- base plate
    # front of the base: flush with the front of the enclosure (plus STAND_TOE_PROUD), instead of the reference's long toe
    y_front = min(tf_world(build_shell().val(), U_REF, W_FLOOR_OUT, zref).BoundingBox().ymin,
                  tf_world(build_cover().val(), U_REF, W_FLOOR_OUT, zref).BoundingBox().ymin)
    y0, y1 = max(y_f - REF_TOE * S, y_front - STAND_TOE_PROUD), y_f + (REF_BASE_D - REF_TOE) * S
    base = rrect_prism(0.0, (y0 + y1) / 2, WEDGE_LONG, y1 - y0, REF_BASE_R * S, 0.0, zb)
    # ---- blade (thin, raked, runs nearly the full length)
    ax, ah = REF_APEX_DY * S, REF_APEX_H * S
    bt = REF_BLADE_T * S
    e = 0.5   # embed into the base for a clean union
    blade_prof = WP("YZ").polyline([(y_f - e * tan_t, zb - e), (y_f + ax, zb + ah), (y_f + ax + bt, zb + ah), (y_f + bt - e * tan_t, zb - e)]).close()
    blade = blade_prof.extrude(STAND_BLADE_L / 2, both=True)
    # ---- gusset ribs (triangular, same raked back + the long gentle slope, with the short shoulder)
    rib_prof = [(y_f - e * tan_t, zb - e), (y_f + ax, zb + ah), (y_f + REF_SHOULDER_DY * S, zb + REF_SHOULDER_H * S),
                (y_f + REF_RIB_END_DY * S, zb - e)]
    body = base.union(blade)
    for off in RIB_X:
        rib = WP("YZ").polyline(rib_prof).close().extrude(RIB_T / 2, both=True).translate((off, 0, 0))
        body = body.union(rib)
    # ---- widened left fin = hollow wiring housing (cavity open at the rear face; the lid closes it)
    fin_x = RIB_X[JACK_FIN]
    fin_t = RIB_T
    xl, xr = fin_x - fin_t / 2, HOUSING_X1
    hous = WP("YZ").polyline(rib_prof).close().extrude(xr - xl).translate((xl, 0, 0))
    hous = hous.intersect(box(xl - 1, xr + 1, y_f - 20, HOUSING_Y_REAR, -1, 200))
    cx0, cx1 = xl + fin_t, xr - HOUSING_WALL_R
    ch_r, ch_l, zc = CEIL_CHAMFER_R, CEIL_CHAMFER_L, HOUSING_CEIL_Z
    cav_pts = [(cx0, zb), (cx1, zb), (cx1, zc - ch_r), (cx1 - ch_r, zc), (cx0 + ch_l, zc), (cx0, zc - ch_l)]
    y_a, y_b = y_f - 10.0, CAVITY_Y_END
    cav = WP("XZ").workplane(offset=-y_b).polyline(cav_pts).close().extrude(y_b - y_a)
    hous = hous.cut(cav)
    body = body.union(hous)
    # ---- blade screw holes: along the housing w axis (perpendicular to the blade), through the blade, with the
    # screw-head counterbore in the blade's REAR face.  Positioned by mapping the chassis's own hole axis.
    w_front = W_FLOOR_OUT - BLADE_GAP
    w_rear = w_front - bt * cos_t
    for sx in WEDGE_SCREW_X:
        thru = cyl(sx, STAND_SCREW_U, w_rear - 3.0, w_front + 0.3, HOLE_D)
        body = body.cut(wp_of(tf_world(thru.val(), U_REF, W_FLOOR_OUT, zref)))   # plain through-hole, no countersink/counterbore
    # ---- jack through the left fin: horizontal barrel hole along x, flange outside (left), nut + body inside (right)
    jack = WP("YZ").workplane(offset=fin_x - fin_t / 2 - 1.0).center(JACK_Y, JACK_AXIS_Z).circle(JACK_HOLE_D / 2).extrude(fin_t + 2.0)
    body = body.cut(jack)
    # ---- square hole through the blade (front wall of the void), along the housing w axis, same axis as the round hole in the cover floor
    sq = box(WIRE_X - SQ_HOLE[0] / 2, WIRE_X + SQ_HOLE[0] / 2, WIRE_U - SQ_HOLE[1] / 2, WIRE_U + SQ_HOLE[1] / 2, w_rear - 0.5, w_front + 0.3)
    body = body.cut(wp_of(tf_world(sq.val(), U_REF, W_FLOOR_OUT, zref)))
    # ---- wordmark on the base top
    if BASE_TEXT:
        y_c = (y_f + REF_RIB_END_DY * S + y1) / 2.0
        body = body.union(wp_of(base_wordmark(zb, y_c)))
    # ---- rubber-foot recesses under the base, 4 corners
    if RUBBER_D > 0:
        for yy in (y0 + 14.0, y1 - 14.0):
            for xx in (-WEDGE_LONG / 2 + 22.0, WEDGE_LONG / 2 - 22.0):
                body = body.cut(cyl(xx, yy, -0.01, RUBBER_DEPTH + 0.01, RUBBER_D))
    return body.val()


# =============================================================================
#  EXPORT
# =============================================================================
def shell_print(s):
    return s.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 180).translate(Vector(0, 0, W_FRONT))

def cover_print(c):
    return c.translate(Vector(0, 0, -W_FLOOR_OUT))

def build_all():
    return {"shell": wp_of(shell_print(build_shell().val())),
            "cover": wp_of(cover_print(build_cover().val())),
            "stand": wp_of(build_stand_final())}

def export_all(out_dir=OUT_DIR):
    os.makedirs(out_dir, exist_ok=True)
    parts = build_all()
    for name, wp in parts.items():
        cq.exporters.export(wp, os.path.join(out_dir, f"z-rated-v3-7in_{name}.stl"), tolerance=0.008, angularTolerance=0.04)
        bb = wp.val().BoundingBox()
        print("wrote", name, [round(v, 1) for v in (bb.xlen, bb.ylen, bb.zlen)])
    return parts

if __name__ == "__main__":
    export_all()
