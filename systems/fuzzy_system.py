from math import isclose


def trimf(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    if isclose(x, b):
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def trapmf(x, a, b, c, d):
    if x <= a or x >= d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)


TEMPERATURE_SETS = {
    "normal": lambda x: trapmf(x, 35.0, 35.0, 36.7, 37.2),
    "rendah": lambda x: trimf(x, 36.8, 37.7, 38.4),
    "sedang": lambda x: trimf(x, 37.9, 38.8, 39.6),
    "tinggi": lambda x: trimf(x, 39.1, 40.0, 40.8),
    "sangat_tinggi": lambda x: trapmf(x, 40.3, 40.8, 42.0, 42.0),
}

DURATION_SETS = {
    "singkat": lambda x: trapmf(x, 0.0, 0.0, 6.0, 18.0),
    "menengah": lambda x: trimf(x, 12.0, 24.0, 42.0),
    "lama": lambda x: trapmf(x, 36.0, 48.0, 72.0, 72.0),
}

CONDITION_SETS = {
    "aktif": lambda x: trapmf(x, 0.0, 0.0, 2.0, 4.0),
    "rewel": lambda x: trimf(x, 3.0, 5.0, 7.0),
    "lemas": lambda x: trapmf(x, 6.0, 8.0, 10.0, 10.0),
}

SEVERITY_SETS = {
    "ringan": lambda x: trapmf(x, 0.0, 0.0, 20.0, 40.0),
    "waspada": lambda x: trimf(x, 30.0, 46.0, 60.0),
    "tinggi": lambda x: trimf(x, 55.0, 70.0, 85.0),
    "kritis": lambda x: trapmf(x, 78.0, 88.0, 100.0, 100.0),
}

SEVERITY_LABELS = {
    "ringan": "Ringan",
    "waspada": "Waspada",
    "tinggi": "Tinggi",
    "kritis": "Kritis",
}

FUZZY_RULE_COUNT = 13

INPUT_LABELS = {
    "normal": "Normal",
    "rendah": "Demam ringan",
    "sedang": "Demam sedang",
    "tinggi": "Demam tinggi",
    "sangat_tinggi": "Sangat tinggi",
    "singkat": "Durasi singkat",
    "menengah": "Durasi menengah",
    "lama": "Durasi lama",
    "aktif": "Masih aktif",
    "rewel": "Mulai rewel",
    "lemas": "Lemas / tidak responsif",
}


def _evaluate_memberships(value, fuzzy_sets):
    return {label: round(function(value), 4) for label, function in fuzzy_sets.items()}


def _severity_recommendations(label):
    recommendations = {
        "ringan": [
            "Pantau suhu ulang dalam beberapa jam dan jaga cairan tetap cukup.",
            "Gunakan pakaian nyaman dan amati perubahan perilaku anak.",
            "Naikkan kewaspadaan bila demam bertahan lebih dari 24 jam.",
        ],
        "waspada": [
            "Catat suhu, durasi, dan respons anak tiap beberapa jam.",
            "Pastikan anak tetap minum dan frekuensi BAK tidak menurun.",
            "Pertimbangkan konsultasi bila demam tidak turun atau anak makin rewel.",
        ],
        "tinggi": [
            "Hubungi tenaga kesehatan untuk arahan lebih lanjut.",
            "Pantau napas, asupan cairan, dan apakah anak sulit dibangunkan.",
            "Jangan menunda pemeriksaan bila durasi demam makin panjang.",
        ],
        "kritis": [
            "Segera cari pertolongan medis atau ke IGD terdekat.",
            "Utamakan observasi napas, kesadaran, dan kemampuan minum.",
            "Bawa catatan suhu, durasi, dan perubahan perilaku saat pemeriksaan.",
        ],
    }
    return recommendations[label]


def _build_rules(temp, duration, condition):
    return [
        {
            "description": "Suhu normal + durasi singkat + anak aktif -> ringan",
            "activation": min(temp["normal"], duration["singkat"], condition["aktif"]),
            "output": "ringan",
        },
        {
            "description": "Demam ringan + durasi singkat + anak aktif -> ringan",
            "activation": min(temp["rendah"], duration["singkat"], condition["aktif"]),
            "output": "ringan",
        },
        {
            "description": "Demam ringan + durasi menengah -> waspada",
            "activation": min(temp["rendah"], duration["menengah"]),
            "output": "waspada",
        },
        {
            "description": "Demam sedang + anak aktif + durasi singkat -> waspada",
            "activation": min(temp["sedang"], condition["aktif"], duration["singkat"]),
            "output": "waspada",
        },
        {
            "description": "Demam sedang + durasi menengah -> tinggi",
            "activation": min(temp["sedang"], duration["menengah"]),
            "output": "tinggi",
        },
        {
            "description": "Demam sedang + anak lemas -> kritis",
            "activation": min(temp["sedang"], condition["lemas"]),
            "output": "kritis",
        },
        {
            "description": "Demam tinggi + anak masih aktif -> tinggi",
            "activation": min(temp["tinggi"], condition["aktif"]),
            "output": "tinggi",
        },
        {
            "description": "Demam tinggi + anak rewel atau durasi menengah -> kritis",
            "activation": min(temp["tinggi"], max(condition["rewel"], duration["menengah"])),
            "output": "kritis",
        },
        {
            "description": "Suhu sangat tinggi -> kritis",
            "activation": temp["sangat_tinggi"],
            "output": "kritis",
        },
        {
            "description": "Durasi lama + demam ringan -> tinggi",
            "activation": min(duration["lama"], temp["rendah"]),
            "output": "tinggi",
        },
        {
            "description": "Durasi lama + demam sedang -> kritis",
            "activation": min(duration["lama"], temp["sedang"]),
            "output": "kritis",
        },
        {
            "description": "Anak lemas + durasi lama -> kritis",
            "activation": min(condition["lemas"], duration["lama"]),
            "output": "kritis",
        },
        {
            "description": "Suhu normal tetapi anak lemas -> tinggi",
            "activation": min(temp["normal"], condition["lemas"]),
            "output": "tinggi",
        },
    ]


def _centroid(rules):
    aggregated = []
    for point in range(101):
        membership = 0.0
        for rule in rules:
            if rule["activation"] <= 0:
                continue
            clipped_output = min(rule["activation"], SEVERITY_SETS[rule["output"]](point))
            membership = max(membership, clipped_output)
        aggregated.append((point, membership))

    denominator = sum(membership for _, membership in aggregated)
    if denominator == 0:
        return 0.0

    numerator = sum(point * membership for point, membership in aggregated)
    return numerator / denominator


def _dominant_label(memberships):
    return max(memberships.items(), key=lambda item: item[1])[0]


def assess_fever(age_months, temperature_c, duration_hours, condition_score):
    temp_memberships = _evaluate_memberships(temperature_c, TEMPERATURE_SETS)
    duration_memberships = _evaluate_memberships(duration_hours, DURATION_SETS)
    condition_memberships = _evaluate_memberships(condition_score, CONDITION_SETS)

    rules = _build_rules(temp_memberships, duration_memberships, condition_memberships)
    fired_rules = [rule for rule in rules if rule["activation"] > 0]
    fired_rules.sort(key=lambda item: item["activation"], reverse=True)

    base_score = round(_centroid(fired_rules), 1)
    final_score = base_score
    alerts = []

    if age_months < 3 and temperature_c >= 38.0:
        final_score = max(final_score, 92.0)
        alerts.append("Usia di bawah 3 bulan dengan suhu >= 38 C perlu penanganan medis segera.")
    if age_months < 6 and temperature_c >= 39.0:
        final_score = min(100.0, final_score + 8.0)
        alerts.append("Bayi kecil dengan demam tinggi punya risiko lebih besar mengalami perburukan.")
    if duration_hours >= 48:
        final_score = min(100.0, final_score + 5.0)
        alerts.append("Demam lebih dari 48 jam perlu evaluasi klinis lebih cepat.")
    if condition_score >= 8:
        final_score = min(100.0, final_score + 10.0)
        alerts.append("Anak tampak sangat lemas, ini termasuk faktor risiko penting.")
    if temperature_c >= 40.5:
        final_score = min(100.0, final_score + 7.0)
        alerts.append("Suhu yang sangat tinggi meningkatkan urgensi pemeriksaan.")

    severity_at_score = _evaluate_memberships(final_score, SEVERITY_SETS)
    severity_key = _dominant_label(severity_at_score)
    severity_label = SEVERITY_LABELS[severity_key]

    input_state = {
        "temperature": INPUT_LABELS[_dominant_label(temp_memberships)],
        "duration": INPUT_LABELS[_dominant_label(duration_memberships)],
        "condition": INPUT_LABELS[_dominant_label(condition_memberships)],
    }

    summary_map = {
        "ringan": "Demam masih cenderung ringan, tetapi tetap perlu dipantau agar tidak berkembang.",
        "waspada": "Demam sudah perlu kewaspadaan karena suhu atau durasi mulai memberi beban lebih besar.",
        "tinggi": "Demam masuk kategori tinggi dan layak diprioritaskan untuk konsultasi medis.",
        "kritis": "Pola suhu, durasi, atau kondisi anak menunjukkan tingkat urgensi yang tinggi.",
    }

    return {
        "base_score": base_score,
        "final_score": round(final_score, 1),
        "severity_key": severity_key,
        "severity_label": severity_label,
        "summary": summary_map[severity_key],
        "alerts": alerts,
        "recommendations": _severity_recommendations(severity_key),
        "input_state": input_state,
        "fired_rules": [
            {
                "description": item["description"],
                "activation_pct": round(item["activation"] * 100),
                "output": SEVERITY_LABELS[item["output"]],
            }
            for item in fired_rules[:5]
        ],
        "gauge_angle": round((final_score / 100.0) * 360.0, 1),
        "disclaimer": "Sistem fuzzy ini adalah pendukung keputusan awal dan bukan pengganti evaluasi dokter.",
    }
