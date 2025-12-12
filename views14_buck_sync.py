from django.shortcuts import render
from ..forms import BuckConverterSyncForm
import matplotlib
matplotlib.use('Agg')  # pentru server
import matplotlib.pyplot as plt
import base64
from io import BytesIO
import numpy as np

def pe14_synchronous_rectification(request):
    form = BuckConverterSyncForm(request.POST or None)
    context = {'form': form}

    if request.method == "POST" and form.is_valid():

        # -----------------------
        # DATE
        # -----------------------
        Vs = form.cleaned_data['Vs']
        Vo = form.cleaned_data['Vo']
        R = form.cleaned_data['R']
        f = form.cleaned_data['f']
        ripple_Vo = form.cleaned_data['ripple_Vo']
        ripple_Io = form.cleaned_data['ripple_Io']
        R_DS_on = form.cleaned_data.get('R_DS_on', 0.05)
        t_rise = form.cleaned_data.get('t_rise', 10e-9)
        t_fall = form.cleaned_data.get('t_fall', 10e-9)
        Vf_diode = form.cleaned_data.get('Vf_diode', 0.7)
        R_L = form.cleaned_data.get('R_L', 4e-3)
        ESR_C = form.cleaned_data.get('ESR_C', 10e-3)

        # -----------------------
        # CALCULE DIRECT ÎN VIEW CU R_L și ESR_C
        # -----------------------

        # 1. Duty-cycle
        D = Vo / Vs

        # 2. Curent mediu de ieșire
        I_L = Vo / R

        # 3. L_min și L pentru ripple țintit
        L_min = ((1 - D) * R) / (2 * f)

        delta_IL = ripple_Io * I_L  # de exemplu 30% ripple

        L = (Vs-Vo)/(delta_IL*f)

        # 4. Ripple curent inductor
        I_max = I_L + delta_IL / 2
        I_min = I_L - delta_IL / 2

        # 5. RMS
        I_rms = np.sqrt(I_min**2 + I_min*I_max + I_max**2) / np.sqrt(3)

        # 6. Tensiune ripple pe condensator cu ESR
        delta_Vo_cap = delta_IL / (8 * L * f**2)
        delta_Vo_real = delta_Vo_cap + I_rms * ESR_C

        # 7. Capacitate
        Vpp = ripple_Vo*Vo
        C = delta_IL/(8*f*Vpp)

        # 8. Pierderi
        P_cond = I_rms**2 * R_DS_on
        P_sw = 0.5 * Vs * I_L * (t_rise + t_fall) * f
        P_diode = I_L * Vf_diode
        P_L = I_rms**2 * R_L
        P_C = I_rms**2 * ESR_C
        P_total = P_cond + P_sw + P_diode + P_L + P_C
        efficiency = (Vo * I_L) / ((Vo * I_L) + P_total)

        # -----------------------
        # CONTEXT
        # -----------------------
        context.update({
            "D": round(D, 4),
            "Io": round(I_L, 4),
            "I_max": round(I_max, 4),
            "I_min": round(I_min, 4),
            "Delta_IL": round(delta_IL, 4),
            "L_min": round(L_min*1e6, 6),
            "L": round(L*1e6, 6),
            "C": round(C*1e6,6),
            "Vpp": round(Vpp, 6),
            "I_rms": round(I_rms, 4),
            "efficiency": round(efficiency*100, 2),
            "P_total": round(P_total, 4),
        })

    return render(request, 'app22_ltspice/pe14_synchronous_rectification.html', context)
