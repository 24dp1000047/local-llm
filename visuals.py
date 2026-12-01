from typing import Tuple

# High-craft crisp SVG thumbnails (80x80 viewBox) styled to look great on
# light/frosted-white rounded-square cards just like the reference screenshot.

SVG_TEMPLATES = {
    "diode": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <line x1="8" y1="54" x2="72" y2="26" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <g transform="rotate(-23 40 40)">
    <rect x="22" y="31" width="36" height="18" rx="4" fill="#f97316" stroke="#ea580c" stroke-width="1.5"/>
    <rect x="22" y="31" width="9" height="18" rx="2" fill="#1e293b"/>
    <rect x="33" y="33" width="16" height="14" fill="#fdba74" opacity="0.45"/>
    <line x1="25" y1="34" x2="55" y2="34" stroke="#ffffff" stroke-width="1.5" opacity="0.5"/>
  </g>
</svg>""",
    "resistor": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <line x1="8" y1="56" x2="72" y2="24" stroke="#94a3b8" stroke-width="3.2" stroke-linecap="round"/>
  <g transform="rotate(-26.5 40 40)">
    <path d="M20 33 C20 29, 27 29, 29 31 L51 31 C53 29, 60 29, 60 33 L60 47 C60 51, 53 51, 51 49 L29 49 C27 51, 20 51, 20 47 Z" fill="#d6b88d" stroke="#a88b60" stroke-width="1.5"/>
    <rect x="26" y="30.5" width="4" height="19" fill="#78350f"/>
    <rect x="34" y="31" width="4" height="18" fill="#111827"/>
    <rect x="42" y="31" width="4" height="18" fill="#ea580c"/>
    <rect x="51" y="30.5" width="3.5" height="19" fill="#eab308"/>
  </g>
</svg>""",
    "breadboard": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#e8edf3"/>
  <g transform="rotate(-12 40 42)">
    <rect x="12" y="24" width="56" height="36" rx="4" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
    <line x1="15" y1="29" x2="65" y2="29" stroke="#ef4444" stroke-width="1.2"/>
    <line x1="15" y1="55" x2="65" y2="55" stroke="#3b82f6" stroke-width="1.2"/>
    <rect x="14" y="40" width="52" height="4" fill="#e2e8f0"/>
    <g fill="#475569">
      <circle cx="20" cy="34" r="1.2"/><circle cx="26" cy="34" r="1.2"/><circle cx="32" cy="34" r="1.2"/><circle cx="38" cy="34" r="1.2"/><circle cx="44" cy="34" r="1.2"/><circle cx="50" cy="34" r="1.2"/><circle cx="56" cy="34" r="1.2"/>
      <circle cx="20" cy="49" r="1.2"/><circle cx="26" cy="49" r="1.2"/><circle cx="32" cy="49" r="1.2"/><circle cx="38" cy="49" r="1.2"/><circle cx="44" cy="49" r="1.2"/><circle cx="50" cy="49" r="1.2"/><circle cx="56" cy="49" r="1.2"/>
    </g>
    <path d="M26 34 C26 14, 44 14, 44 49" fill="none" stroke="#ef4444" stroke-width="2" stroke-linecap="round"/>
    <path d="M32 49 C32 22, 56 20, 56 34" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round"/>
    <path d="M20 49 C20 66, 38 66, 38 49" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linecap="round"/>
  </g>
</svg>""",
    "power-supply": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#e8edf3"/>
  <rect x="14" y="22" width="52" height="36" rx="4" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="16" y="31" width="12" height="16" rx="1.5" fill="#cbd5e1" stroke="#64748b"/>
  <rect x="33" y="26" width="12" height="10" rx="2" fill="#0f172a" stroke="#475569"/>
  <circle cx="54" cy="31" r="4" fill="#10b981"/>
  <rect x="52" y="42" width="8" height="10" rx="1" fill="#eab308"/>
  <circle cx="26" cy="52" r="2.2" fill="#ef4444"/>
  <text x="34" y="51" font-family="monospace" font-size="8" font-weight="bold" fill="#38bdf8">5V DC</text>
</svg>""",
    "capacitor": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <line x1="34" y1="46" x2="34" y2="70" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <line x1="46" y1="46" x2="46" y2="66" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <rect x="24" y="16" width="32" height="34" rx="6" fill="#0284c7" stroke="#0369a1" stroke-width="1.5"/>
  <rect x="46" y="16" width="7" height="34" fill="#e0f2fe"/>
  <ellipse cx="40" cy="18" rx="15" ry="4" fill="#bae6fd"/>
  <text x="47" y="34" font-family="sans-serif" font-size="9" font-weight="bold" fill="#0369a1">-</text>
</svg>""",
    "transistor": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <line x1="30" y1="42" x2="30" y2="68" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <line x1="40" y1="42" x2="40" y2="68" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <line x1="50" y1="42" x2="50" y2="68" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <rect x="24" y="18" width="32" height="26" rx="5" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>
  <text x="29" y="34" font-family="monospace" font-size="8" fill="#cbd5e1">2N22</text>
</svg>""",
    "led": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <line x1="34" y1="48" x2="34" y2="70" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <line x1="46" y1="48" x2="46" y2="65" stroke="#94a3b8" stroke-width="3" stroke-linecap="round"/>
  <path d="M26 44 L26 28 A14 14 0 0 1 54 28 L54 44 Z" fill="#ef4444" opacity="0.88" stroke="#dc2626" stroke-width="1.5"/>
  <rect x="23" y="42" width="34" height="6" rx="2" fill="#dc2626"/>
  <circle cx="35" cy="24" r="3" fill="#ffffff" opacity="0.5"/>
</svg>""",
    "ic": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <g stroke="#64748b" stroke-width="3" stroke-linecap="round">
    <line x1="26" y1="12" x2="26" y2="68"/><line x1="35" y1="12" x2="35" y2="68"/>
    <line x1="45" y1="12" x2="45" y2="68"/><line x1="54" y1="12" x2="54" y2="68"/>
  </g>
  <rect x="18" y="20" width="44" height="40" rx="4" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>
  <circle cx="25" cy="27" r="2.5" fill="#64748b"/>
  <text x="30" y="44" font-family="monospace" font-size="9" font-weight="bold" fill="#94a3b8">IC</text>
</svg>""",
    "inductor": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <path d="M12 46 L22 46 A6 10 0 0 1 34 46 A6 10 0 0 1 46 46 A6 10 0 0 1 58 46 L68 46" fill="none" stroke="#b45309" stroke-width="4" stroke-linecap="round"/>
</svg>""",
    "battery": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <rect x="26" y="18" width="28" height="46" rx="5" fill="#0f172a" stroke="#334155" stroke-width="1.5"/>
  <rect x="34" y="12" width="12" height="6" rx="2" fill="#94a3b8"/>
  <rect x="26" y="18" width="28" height="14" rx="4" fill="#f59e0b"/>
  <text x="36" y="49" font-family="sans-serif" font-size="14" font-weight="bold" fill="#10b981">+</text>
</svg>""",
    "atom": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <ellipse cx="40" cy="40" rx="26" ry="10" fill="none" stroke="#38bdf8" stroke-width="2" transform="rotate(30 40 40)"/>
  <ellipse cx="40" cy="40" rx="26" ry="10" fill="none" stroke="#818cf8" stroke-width="2" transform="rotate(-30 40 40)"/>
  <ellipse cx="40" cy="40" rx="26" ry="10" fill="none" stroke="#34d399" stroke-width="2" transform="rotate(90 40 40)"/>
  <circle cx="40" cy="40" r="6" fill="#f472b6"/>
</svg>""",
    "molecule": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="24" y1="50" x2="40" y2="28" stroke="#94a3b8" stroke-width="3.5"/>
  <line x1="56" y1="50" x2="40" y2="28" stroke="#94a3b8" stroke-width="3.5"/>
  <circle cx="40" cy="28" r="10" fill="#ef4444"/>
  <circle cx="24" cy="50" r="7" fill="#e2e8f0"/>
  <circle cx="56" cy="50" r="7" fill="#e2e8f0"/>
</svg>""",
    "dna": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <path d="M24 14 C56 28, 24 52, 56 66" fill="none" stroke="#38bdf8" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M56 14 C24 28, 56 52, 24 66" fill="none" stroke="#f472b6" stroke-width="3.5" stroke-linecap="round"/>
  <line x1="30" y1="22" x2="50" y2="22" stroke="#34d399" stroke-width="2.2"/>
  <line x1="32" y1="40" x2="48" y2="40" stroke="#fbbf24" stroke-width="2.2"/>
  <line x1="30" y1="58" x2="50" y2="58" stroke="#34d399" stroke-width="2.2"/>
</svg>""",
    "wave": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="10" y1="40" x2="70" y2="40" stroke="#334155" stroke-width="1.5"/>
  <path d="M10 40 Q20 14, 30 40 T50 40 T70 40" fill="none" stroke="#38bdf8" stroke-width="3" stroke-linecap="round"/>
  <path d="M10 40 Q20 62, 30 40 T50 40 T70 40" fill="none" stroke="#34d399" stroke-width="2" stroke-dasharray="3 3"/>
</svg>""",
    "lens": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <path d="M40 14 Q54 40 40 66 Q26 40 40 14 Z" fill="#38bdf8" opacity="0.35" stroke="#7dd3fc" stroke-width="2"/>
  <line x1="12" y1="28" x2="40" y2="28" stroke="#fbbf24" stroke-width="2"/>
  <line x1="40" y1="28" x2="68" y2="46" stroke="#fbbf24" stroke-width="2"/>
  <line x1="12" y1="52" x2="40" y2="52" stroke="#fbbf24" stroke-width="2"/>
  <line x1="40" y1="52" x2="68" y2="34" stroke="#fbbf24" stroke-width="2"/>
</svg>""",
    "flask": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <path d="M33 16 L47 16 M35 16 L35 32 L20 60 Q18 64 23 64 L57 64 Q62 64 60 60 L45 32 L45 16" fill="none" stroke="#cbd5e1" stroke-width="2.5" stroke-linejoin="round"/>
  <path d="M26 49 L54 49 L59 60 Q60 62 56 62 L24 62 Q20 62 21 60 Z" fill="#34d399" opacity="0.75"/>
  <circle cx="36" cy="55" r="2" fill="#a7f3d0"/><circle cx="44" cy="52" r="1.5" fill="#a7f3d0"/>
</svg>""",
    "circuit": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <path d="M14 26 L30 26 L38 18 L54 18 M14 54 L34 54 L44 44 L66 44 M40 26 L40 40 L66 40" fill="none" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="14" cy="26" r="3" fill="#38bdf8"/><circle cx="54" cy="18" r="3" fill="#38bdf8"/>
  <circle cx="14" cy="54" r="3" fill="#38bdf8"/><circle cx="66" cy="44" r="3" fill="#38bdf8"/>
  <circle cx="66" cy="40" r="3" fill="#fbbf24"/>
</svg>""",
    "motor": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#f4f6f9"/>
  <rect x="20" y="24" width="38" height="32" rx="6" fill="#64748b" stroke="#334155" stroke-width="1.5"/>
  <rect x="58" y="36" width="12" height="8" rx="2" fill="#cbd5e1" stroke="#475569"/>
  <rect x="12" y="31" width="8" height="18" rx="2" fill="#f59e0b"/>
  <text x="29" y="44" font-family="sans-serif" font-size="11" font-weight="bold" fill="#f8fafc">M</text>
</svg>""",
    "sensor": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <rect x="22" y="26" width="36" height="28" rx="5" fill="#0284c7" stroke="#38bdf8" stroke-width="1.5"/>
  <circle cx="33" cy="40" r="6" fill="#0f172a" stroke="#94a3b8" stroke-width="2"/>
  <circle cx="47" cy="40" r="6" fill="#0f172a" stroke="#94a3b8" stroke-width="2"/>
  <path d="M30 18 Q40 12 50 18" fill="none" stroke="#34d399" stroke-width="2" stroke-linecap="round"/>
</svg>""",
    "magnet": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <path d="M24 20 L24 44 A16 16 0 0 0 56 44 L56 20" fill="none" stroke="#ef4444" stroke-width="10" stroke-linecap="butt"/>
  <rect x="19" y="16" width="10" height="9" fill="#e2e8f0"/>
  <rect x="51" y="16" width="10" height="9" fill="#38bdf8"/>
</svg>""",
    "cell": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <ellipse cx="40" cy="40" rx="26" ry="20" fill="#10b981" opacity="0.25" stroke="#34d399" stroke-width="2.5"/>
  <circle cx="42" cy="38" r="9" fill="#818cf8" opacity="0.85"/>
  <ellipse cx="26" cy="44" rx="5" ry="2.5" fill="#fbbf24" transform="rotate(-25 26 44)"/>
  <circle cx="52" cy="48" r="2.5" fill="#38bdf8"/>
</svg>""",
    "prism": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="10" y1="42" x2="34" y2="38" stroke="#ffffff" stroke-width="2.5"/>
  <polygon points="40,18 60,58 20,58" fill="#38bdf8" opacity="0.28" stroke="#7dd3fc" stroke-width="2"/>
  <line x1="48" y1="36" x2="70" y2="30" stroke="#ef4444" stroke-width="2"/>
  <line x1="49" y1="40" x2="70" y2="40" stroke="#34d399" stroke-width="2"/>
  <line x1="50" y1="44" x2="70" y2="50" stroke="#818cf8" stroke-width="2"/>
</svg>""",
    "gear": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <circle cx="40" cy="40" r="18" fill="none" stroke="#94a3b8" stroke-width="8" stroke-dasharray="7 5"/>
  <circle cx="40" cy="40" r="9" fill="#0f172a" stroke="#38bdf8" stroke-width="2.5"/>
</svg>""",
    "and-gate": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="12" y1="31" x2="26" y2="31" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <line x1="12" y1="49" x2="26" y2="49" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M26 22 L42 22 A18 18 0 0 1 42 58 L26 58 Z" fill="#1e293b" stroke="#38bdf8" stroke-width="2.5" stroke-linejoin="round"/>
  <line x1="60" y1="40" x2="70" y2="40" stroke="#fbbf24" stroke-width="2.5" stroke-linecap="round"/>
</svg>""",
    "or-gate": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="12" y1="31" x2="27" y2="31" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <line x1="12" y1="49" x2="27" y2="49" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M22 22 Q32 40 22 58 Q46 58 60 40 Q46 22 22 22 Z" fill="#1e293b" stroke="#38bdf8" stroke-width="2.5" stroke-linejoin="round"/>
  <line x1="60" y1="40" x2="70" y2="40" stroke="#fbbf24" stroke-width="2.5" stroke-linecap="round"/>
</svg>""",
    "not-gate": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="12" y1="40" x2="24" y2="40" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <polygon points="24,23 52,40 24,57" fill="#1e293b" stroke="#38bdf8" stroke-width="2.5" stroke-linejoin="round"/>
  <circle cx="56" cy="40" r="4" fill="#0f172a" stroke="#f472b6" stroke-width="2.5"/>
  <line x1="60" y1="40" x2="70" y2="40" stroke="#fbbf24" stroke-width="2.5" stroke-linecap="round"/>
</svg>""",
    "xor-gate": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <line x1="11" y1="31" x2="24" y2="31" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <line x1="11" y1="49" x2="24" y2="49" stroke="#34d399" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M18 22 Q27 40 18 58" fill="none" stroke="#a78bfa" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M25 22 Q34 40 25 58 Q48 58 61 40 Q48 22 25 22 Z" fill="#1e293b" stroke="#38bdf8" stroke-width="2.5" stroke-linejoin="round"/>
  <line x1="61" y1="40" x2="70" y2="40" stroke="#fbbf24" stroke-width="2.5" stroke-linecap="round"/>
</svg>""",
    "default": """<svg viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">
  <rect width="80" height="80" rx="14" fill="#0f172a"/>
  <circle cx="40" cy="40" r="20" fill="none" stroke="#38bdf8" stroke-width="2.5"/>
  <circle cx="40" cy="40" r="8" fill="#818cf8"/>
  <circle cx="55" cy="25" r="3.5" fill="#34d399"/>
</svg>""",
}

KEYWORD_MAP = [
    (["diode", "1n4148", "1n4007", "rectifier", "zener", "schottky"], "diode"),
    (["resistor", "ohm", "kω", "pull-down", "pull-up", "potentiometer"], "resistor"),
    (["breadboard", "jumper", "wire", "prototype"], "breadboard"),
    (["power supply", "5 v", "5v", "dc supply", "voltage regulator", "adapter"], "power-supply"),
    (["capacitor", "farad", "µf", "pf", "nf"], "capacitor"),
    (["transistor", "mosfet", "bjt", "npn", "pnp", "2n2222"], "transistor"),
    (["led", "light emitting", "indicator"], "led"),
    (["ic", "chip", "555", "op-amp", "microcontroller", "gate", "logic"], "ic"),
    (["inductor", "coil", "choke", "henry"], "inductor"),
    (["battery", "cell", "lipo", "9v"], "battery"),
    (["atom", "electron", "proton", "neutron", "orbital", "quantum"], "atom"),
    (["molecule", "h2o", "co2", "bond", "chemical", "compound"], "molecule"),
    (["dna", "rna", "gene", "helix", "protein", "biology"], "dna"),
    (["wave", "frequency", "oscilloscope", "sine", "signal", "ac"], "wave"),
    (["lens", "optic", "refraction", "photon", "laser", "mirror"], "lens"),
    (["flask", "beaker", "acid", "reaction", "solution", "chemistry"], "flask"),
    (["circuit", "pcb", "schematic", "ground", "gnd"], "circuit"),
    (["motor", "servo", "stepper", "actuator", "dc motor"], "motor"),
    (["sensor", "ultrasonic", "thermistor", "photodiode", "ldr", "dht"], "sensor"),
    (["magnet", "magnetic", "flux", "solenoid", "pole"], "magnet"),
    (["cell", "mitochondria", "nucleus", "membrane", "chloroplast"], "cell"),
    (["prism", "spectrum", "dispersion", "rainbow", "wavelength"], "prism"),
    (["gear", "torque", "pulley", "lever", "mechanical"], "gear"),
    (["and gate", "nand gate"], "and-gate"),
    (["or gate", "nor gate"], "or-gate"),
    (["not gate", "inverter"], "not-gate"),
    (["xor gate", "xnor gate"], "xor-gate"),
]


def get_thumbnail_svg(title: str = "", icon: str = "") -> str:
    key = (icon or "").strip().lower()
    if key in SVG_TEMPLATES:
        return SVG_TEMPLATES[key]
    haystack = f"{key} {title}".lower()
    for keywords, template_key in KEYWORD_MAP:
        if any(kw in haystack for kw in keywords):
            return SVG_TEMPLATES[template_key]
    return SVG_TEMPLATES["default"]


def match_demo_response(prompt: str) -> Tuple[str, str]:
    p = (prompt or "").lower()
    if "diode" in p or "and gate" in p or "breadboard" in p or "circuit" in p or "logic" in p:
        thinking = (
            "The user is asking about building a basic diode-resistor logic gate circuit. "
            "I should list the exact physical components as visual cards, show the Boolean/voltage equation, "
            "and provide a clean schematic diagram."
        )
        answer = """### 1. Components Required (Diode-Resistor AND Gate)

```visual-cards
[
  {"title": "2 × 1N4148 diodes", "description": "Permit current predominantly in one direction.", "icon": "diode"},
  {"title": "1 × 10 kΩ resistor", "description": "Pulls the output toward ground when both inputs are LOW.", "icon": "resistor"},
  {"title": "1 × Breadboard and jumper wires", "description": "Allows connections without soldering.", "icon": "breadboard"},
  {"title": "5 V regulated DC power supply", "description": "Provides the electrical energy.", "icon": "power-supply"}
]
```

### 2. Circuit Principle & Equations

For a 2-input diode AND gate with a pull-up resistor $R$ connected to $V_{CC} = 5\\text{ V}$, the output voltage $V_{\\text{out}}$ is:

$$V_{\\text{out}} = \\begin{cases} V_{\\text{in}} + V_F \\approx 0.7\\text{ V (LOW)} & \\text{if } A = 0 \\text{ or } B = 0 \\\\ V_{CC} = 5.0\\text{ V (HIGH)} & \\text{if } A = 1 \\text{ and } B = 1 \\end{cases}$$

### 3. Signal Flow Diagram

```mermaid
flowchart LR
    VCC["5V DC Supply"] --> R["10 kΩ Resistor"]
    R --> OUT["Output Y"]
    A["Input A"] -->|1N4148 Cathode| OUT
    B["Input B"] -->|1N4148 Cathode| OUT
```

### 4. Simulate the Circuit

Connect both diode cathodes to inputs $A$ and $B$, tie their anodes to the shared output node $Y$, and measure $V_{\\text{out}}$ across all 4 input combinations $(00, 01, 10, 11)$."""
        return thinking, answer

    if "rc" in p or "filter" in p or "capacitor" in p:
        thinking = "Explaining an RC low-pass filter with visual cards, cutoff frequency equation, and Bode magnitude plot."
        answer = """### 1. RC Low-Pass Filter Components

```visual-cards
[
  {"title": "1 × 10 kΩ resistor", "description": "Limits current and sets the time constant with the capacitor.", "icon": "resistor"},
  {"title": "1 × 100 nF capacitor", "description": "Shunts high-frequency AC signals to ground.", "icon": "capacitor"},
  {"title": "Sine wave / Signal source", "description": "Supplies variable-frequency input voltage Vin(t).", "icon": "wave"}
]
```

### 2. Cutoff Frequency

The $-3\\text{ dB}$ cutoff frequency $f_c$ is given by:

$$f_c = \\frac{1}{2\\pi R C} = \\frac{1}{2\\pi (10^4\\,\\Omega)(10^{-7}\\,\\text{F})} \\approx 159.15\\text{ Hz}$$

### 3. Frequency Response Curve

```chart
{
  "type": "line",
  "data": {
    "labels": ["10 Hz", "50 Hz", "159 Hz", "500 Hz", "1 kHz", "5 kHz"],
    "datasets": [{
      "label": "Gain |H(f)|",
      "data": [0.998, 0.954, 0.707, 0.303, 0.157, 0.032],
      "borderColor": "#38bdf8",
      "backgroundColor": "rgba(56, 189, 248, 0.18)",
      "fill": true,
      "tension": 0.35
    }]
  }
}
```"""
        return thinking, answer

    thinking = "Providing a structured scientific and visual demonstration response in Demo Mode."
    answer = f"""### Scientific & Visual Overview

You asked: **"{prompt}"**

*(Currently running in **Demo Mode** — connect **Ollama** with `qwen3:4b` in the top bar for live local inference.)*

```visual-cards
[
  {"title": "Qwen3 4B Local Engine", "description": "Runs 100% offline on your machine via Ollama or LM Studio.", "icon": "ic"},
  {"title": "Scientific Equations (KaTeX)", "description": "Renders inline and block LaTeX physics, chemistry, and math.", "icon": "atom"},
  {"title": "Diagrams & Visual Cards", "description": "Generates structured component cards, Mermaid graphs, SVGs, and plots.", "icon": "circuit"}
]
```

Example relation rendered with KaTeX:

$$E = \\hbar \\omega = \\frac{{hc}}{{\\lambda}}$$

```mermaid
flowchart LR
    Prompt["Your Scientific Prompt"] --> Qwen["Qwen3 4B (Local)"]
    Qwen --> Cards["Visual Component Cards"]
    Qwen --> Math["LaTeX Equations"]
    Qwen --> Graph["Mermaid / Charts"]
```"""
    return thinking, answer
