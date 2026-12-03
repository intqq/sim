from pathlib import Path
import csv
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, KeepTogether
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Task1_Model_B_Report.pdf"
CSV = ROOT / "results" / "csv" / "reference_error_summary.csv"
PLOTS = ROOT / "results" / "plots"

font_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DejaVu", str(font_dir / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(font_dir / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu", boldItalic="DejaVu-Bold")
styles = getSampleStyleSheet()
for _style in styles.byName.values():
    _style.fontName = "DejaVu"
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontSize=22, leading=27, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=13, leading=18, alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontSize=15, leading=19, spaceBefore=12, spaceAfter=7))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontSize=11, leading=14, spaceBefore=8, spaceAfter=4))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontSize=9, leading=13, spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontSize=7, leading=9))
styles.add(ParagraphStyle(name="Captionx", parent=styles["BodyText"], fontSize=8, leading=10, alignment=TA_CENTER, spaceAfter=8))

def P(s, style="Bodyx"):
    return Paragraph(s, styles[style])

def fmt(x, digits=3):
    try:
        return f"{float(x):.{digits}f}"
    except Exception:
        return str(x)

with CSV.open(newline="") as f:
    rows = list(csv.DictReader(f))
if not rows:
    raise RuntimeError(f"No experiment error rows found in {CSV}. Run scripts/analyse_results.py first.")

# Only the 20 main matrix runs; reference check is described separately.
rows = [r for r in rows if r["tag"].startswith(("Euler_", "RK4_", "implicit_", "implicitfast_"))]

story = []
story += [Spacer(1, 38*mm), P("ASSIGNMENT 1", "CoverSub"),
          P("Influence of the Numerical Integrator<br/>and Time Step on Simulation Results", "CoverTitle"),
          P("Model B — Chebyshev Lambda Mechanism", "CoverSub"),
          Spacer(1, 16*mm),
          P("<b>Course:</b> Simulation of Robotic Systems", "CoverSub"),
          P("<b>Student:</b> Majid Ali &nbsp;&nbsp; <b>Student ID:</b> 512514", "CoverSub"),
          P("<b>Software:</b> MuJoCo 3.17.0, Python 3.12.3", "CoverSub"),
          Spacer(1, 28*mm),
          P("ITMO University", "CoverSub"), PageBreak()]

story += [P("Abstract", "H1x"),
P("This work studies the influence of numerical integration method and integration time step on a simulated closed-chain Chebyshev lambda mechanism. Four MuJoCo integrators (Euler, RK4, implicit, and implicitfast) were tested at five time steps from 0.0001 s to 0.05 s. A refined RK4 trajectory was used as the numerical reference and checked by halving its time step. Endpoint trajectory error, crank-angle error, loop-closure residual, computation time, and instability warnings were examined. For the selected representative parameters, the implicit integrator at 0.0005 s gave a useful balance between accuracy and computation time. The study also examined loop-constraint removal, initial-angle perturbations, and actuator-gain sensitivity.", "Bodyx")]

story += [P("1. Aim and model description", "H1x"),
P("The aim is to investigate how the numerical integrator and time step affect simulation accuracy, stability, constraint satisfaction, and computational cost. Model B is a planar four-bar Chebyshev lambda linkage. The ground link has length O1O2 = 2a, the crank O1B = a, the coupler BP = 5a, and the rocker O2C = 2.5a. Point C is at the midpoint of the coupler, so BC = CP = 2.5a. A connect equality constraint closes the kinematic loop at C.", "Bodyx"),
P("The assignment description did not specify a separate numerical parameter set for Model B. The following representative values were selected and kept constant throughout the integrator/time-step matrix; they are assumptions for this study, not instructor-provided values.", "Bodyx")]

param_data = [["Parameter", "Chosen value", "Reason"],
["a", "0.1 m", "Compact mechanism geometry"],
["rho", "1.0 kg/m", "Simple uniform-link linear density"],
["omega", "1.0 rad/s", "Moderate commanded crank speed"],
["kv", "10 N m s/rad", "Moderate actuator gain"],
["T_end", "10 s", "Includes startup and sustained motion"]]
t = Table(param_data, colWidths=[35*mm, 42*mm, 88*mm], repeatRows=1)
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#263b53")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),0.4,colors.grey),("FONTNAME",(0,0),(-1,0),"DejaVu-Bold"),("FONTSIZE",(0,0),(-1,-1),8),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf2f7")]),("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6)]))
story += [t, Spacer(1, 6),
P("The resulting moving-link masses are 0.10 kg (crank), 0.50 kg (coupler), and 0.25 kg (rocker). Gravity is disabled. The links are represented as thin uniform rods. The crank is driven by a velocity actuator with torque law tau = kv(omega - crank angular velocity). The initial upper-branch geometry is O1=(0,0), O2=(2a,0), B=(a,0), C=(1.5a, sqrt(6)a), and P=(2a, 2sqrt(6)a). The initial loop-closure residual was 1.48e-13 m.", "Bodyx")]

story += [P("2. Experimental method and metrics", "H1x"),
P("The same geometry, physical parameters, initial configuration, actuator command, and solver settings were used for all 20 matrix runs. The four integrators were Euler, RK4, implicit, and implicitfast. Each was tested at dt = 0.0001, 0.0005, 0.001, 0.01, and 0.05 s, spanning a factor of 500.", "Bodyx"),
P("<b>Metrics:</b> (1) RMS and maximum position error of endpoint P quantify output-trajectory deviation from the reference; (2) RMS and maximum crank-angle error quantify input-joint response deviation; (3) maximum loop-closure residual measures the distance between points that should coincide at C; (4) wall-clock runtime measures computational cost; and (5) MuJoCo instability warnings and finite-state checks help identify numerical failure. A finite CSV file alone does not establish that a run is valid.", "Bodyx"),
P("3. Reference-solution verification", "H1x"),
P("The reference was RK4 at dt = 1e-4 s. It was checked against RK4 at dt = 5e-5 s. The maximum P-position difference was 2.9684e-9 m and the RMS difference was 3.2142e-11 m. The maximum loop-closure residuals were 5.6987e-4 m for both reference runs. Halving an already small time step therefore did not materially change the reference trajectory. This is a numerical convergence check, not a proof of an exact analytical solution.", "Bodyx")]

story += [P("4. Main experiment results", "H1x"),
P("Errors are relative to the RK4 1e-4 s reference. Runtimes are specific to the Codespaces environment and are not hardware-independent.", "Bodyx")]
table_data = [["Integrator","dt (s)","P RMS (mm)","P max (mm)","Closure (mm)","Time (s)","Warning"]]
for r in rows:
    table_data.append([
        r["integrator"], f'{float(r["dt_s"]):g}',
        fmt(float(r["p_rms_error_m"])*1000, 3),
        fmt(float(r["p_max_error_m"])*1000, 3),
        fmt(float(r["max_closure_error_m"])*1000, 3),
        fmt(r["wall_time_s"], 3),
        "Yes" if (r["integrator"]=="Euler" and float(r["dt_s"])>=0.01) or (r["integrator"]=="RK4" and float(r["dt_s"])>=0.001) else "No"
    ])
t = Table(table_data, colWidths=[25*mm,17*mm,25*mm,25*mm,25*mm,20*mm,18*mm], repeatRows=1)
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#263b53")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),0.35,colors.grey),("FONTNAME",(0,0),(-1,0),"DejaVu-Bold"),("FONTSIZE",(0,0),(-1,-1),6.6),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#edf2f7")]),("LEFTPADDING",(0,0),(-1,-1),3),("RIGHTPADDING",(0,0),(-1,-1),3)]))
story += [t, Spacer(1, 6),
P("Note: Euler at 0.01 and 0.05 s printed instability warnings. RK4 printed warnings at 0.001, 0.01, and 0.05 s. These warning runs are retained in the table for completeness but should not be interpreted as valid physical predictions.", "Smallx")]

for fn, caption in [
    ("p_rms_error_vs_dt.png","Figure 1. RMS endpoint-position error versus integration time step."),
    ("p_max_error_vs_dt.png","Figure 2. Maximum endpoint-position error versus integration time step."),
    ("computation_time_vs_dt.png","Figure 3. Computation time versus integration time step.")
]:
    path = PLOTS / fn
    if path.exists():
        im = Image(str(path))
        im._restrictSize(165*mm, 88*mm)
        story += [Spacer(1, 5), im, P(caption, "Captionx")]
    else:
        story += [P("Missing plot file: " + fn, "Bodyx")]

story += [PageBreak(), P("5. Answers to the assignment questions", "H1x"),
P("Question 1 — Correct model and reference verification", "H2x"),
P("The model is a planar four-bar Chebyshev lambda linkage with the specified link-length ratios and a connect constraint at C. The initial connect-point residual was approximately 1.48e-13 m. The reference was verified by comparing RK4 at 1e-4 s with RK4 at 5e-5 s; their maximum endpoint trajectory difference was 2.97e-9 m. This supports the selected reference solution.", "Bodyx"),
P("Question 2 — Comparison metrics", "H2x"),
P("Endpoint P trajectory error measures observable output accuracy; crank-angle error measures the driven input-joint response; loop-closure residual measures constraint satisfaction; runtime measures computational cost; and instability warnings/state finiteness indicate numerical failure. Using several metrics avoids accepting a trajectory merely because the program completed or wrote finite values.", "Bodyx"),
P("Question 3 — Error dependence on time step", "H2x"),
P("Euler and RK4 are accurate at 1e-4 s but deteriorate strongly as the time step increases. At 5e-4 s, Euler has about 231 mm RMS endpoint error and RK4 has about 128 mm maximum loop-closure residual. The implicit methods are much more robust at 5e-4 and 1e-3 s. At 1e-2 s their maximum endpoint errors rise to approximately 65 mm and closure residuals to about 14 mm. At 5e-2 s they also become physically inaccurate. Larger steps reduce runtime but eventually produce unacceptable errors.", "Bodyx"),
P("Question 4 — Loss of qualitative correctness", "H2x"),
P("There is no single threshold independent of integrator. Euler already has severe trajectory error at 5e-4 s without an instability warning. RK4 at 5e-4 s has a large closure violation without a warning. Explicit warnings appear for Euler at 1e-2 and 5e-2 s, and RK4 at 1e-3, 1e-2, and 5e-2 s. The implicit methods avoid warnings in this matrix but lose accuracy at 1e-2 s and become very inaccurate at 5e-2 s. Accuracy and constraint satisfaction can therefore fail before an explicit instability warning.", "Bodyx"),
P("Question 5 — Recommended integrator and time step", "H2x"),
P("For this model and test environment, implicit at dt = 5e-4 s gives a good measured balance: P RMS error 0.172 mm, maximum P error 2.154 mm, maximum closure residual 0.210 mm, and runtime 0.565 s. Implicitfast is nearly equivalent (0.172 mm RMS, 2.155 mm maximum, 0.210 mm closure) and took 0.575 s in this run. The small runtime difference is not a general performance claim. RK4 at 1e-4 s remains the reference setting.", "Bodyx"),
P("Question 6 — Physical versus numerical effects", "H2x"),
P("Physical model effects include the actuator startup transient as the crank accelerates toward the commanded speed. The actuator supplies energy, so mechanical energy is not expected to be conserved. Gravity and contact are disabled. Numerical effects include time-step-dependent trajectory error, loop-closure drift, extreme joint-angle deviations, and instability warnings. Comparing identical physical models at different time steps and integrators helps distinguish numerical effects from intended dynamics.", "Bodyx"),
P("Question 7 — Deliberately broken model", "H2x"),
P("The connect equality constraint at C was disabled while leaving the other model components unchanged. Over 2 s, the maximum separation between the points that should coincide at C reached 0.07620 m (76.2 mm). The mechanism no longer behaves as a closed four-bar linkage. The growing separation is direct evidence that the loop constraint is essential.", "Bodyx"),
P("Question 8 — Relation to other time parameters", "H2x"),
P("The integration step is the numerical interval used by MuJoCo to advance the continuous-time model. The velocity actuator is evaluated by the simulator and there is no separately sampled digital-controller period in this experiment. Contact dynamics are absent, and no contact time constant was introduced. Thus, controller-period and contact-time-constant matching were not experimentally tested. In a sampled-control system, the control period should resolve the fastest relevant dynamics; a coarse control period can add tracking error even with a small integration step. Any contact or constraint time constants in a more detailed model would also need to be resolved by a sufficiently small step.", "Bodyx"),
P("Question 9 — Sensitivity to initial conditions", "H2x"),
P("The initial crank angle was perturbed by 1e-4 and 1e-3 rad using implicitfast at dt = 5e-4 s. Maximum closure residual increased from 0.210 mm at zero perturbation to 0.228 mm and 0.389 mm, respectively. This shows sensitivity of constraint satisfaction to initial configuration. This supplementary test did not calculate point-by-point divergence between complete endpoint trajectories, so it does not establish a trajectory-divergence growth rate.", "Bodyx"),
P("Question 10 — Influence of a model parameter", "H2x"),
P("The velocity-actuator gain kv was varied to 5, 10, and 20 N m s/rad. Final crank velocities were approximately 0.500, 1.000, and 2.000 rad/s, while maximum closure residuals were 0.106, 0.210, and 0.412 mm. Actuator gain strongly affects the driven response and also changes the numerical constraint residual. Higher gain produces a more aggressive drive response and a larger residual in these tests.", "Bodyx"),
P("Question 11 — Doubtful result and proposed check", "H2x"),
P("A potentially misleading result is a run that writes finite CSV values even though MuJoCo printed an instability warning. Finite saved values do not prove that the simulated motion is physically meaningful. Warning runs were therefore classified as unstable and their errors were not treated as valid performance evidence. A suitable additional check is to repeat the run with a smaller step, inspect joint trajectories and constraint residuals, and verify that the state remains finite without solver warnings.", "Bodyx")]

story += [P("6. Conclusions", "H1x"),
P("The integration method and time step strongly influence simulation reliability. The RK4 reference at 1e-4 s is supported by a half-step convergence check. For the chosen parameters, the implicit integrator at 5e-4 s offers a useful balance between accuracy and computation time. Explicit methods can produce severe errors or instability at relatively small steps, while implicit methods also lose physical accuracy when the step becomes too large. A simulation may violate constraints before a solver warning appears, so trajectory errors, constraint residuals, warnings, and runtime must be considered together. Disabling loop closure produced a 76.2 mm separation at the nominal joint, and actuator-gain variation changed both crank response and closure residual.", "Bodyx"),
P("7. Reproducibility and limitations", "H1x"),
P("The project contains the MuJoCo model, experiment scripts, analysis scripts, CSV outputs, and plots. The experiment can be reproduced from the project directory by activating the virtual environment and running the validation, experiment, analysis, and supplementary-test scripts. The physical parameters are representative choices because no Model B-specific numerical values were supplied in the assignment materials. The study is simulation-only, uses idealized links, and excludes gravity and contact. The initial-condition test evaluates closure-residual sensitivity rather than full trajectory divergence; the controller-period and contact-time-constant discussion is conceptual because those features are not present in this model.", "Bodyx"),
P("<b>Reproduction commands</b>", "H2x"),
P("source .venv/bin/activate<br/>python scripts/validate_model.py<br/>python scripts/run_experiments.py<br/>python scripts/analyse_results.py<br/>python scripts/supplementary_tests.py", "Smallx")]

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(18*mm, 12*mm, "Simulation of Robotic Systems — Assignment 1, Model B")
    canvas.drawRightString(A4[0]-18*mm, 12*mm, f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=17*mm, leftMargin=17*mm, topMargin=16*mm, bottomMargin=20*mm, title="Assignment 1 — Model B", author="Majid Ali")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Created: {OUT}")
