from collections import defaultdict
from dataclasses import dataclass


SYMPTOM_CATALOG = [
    {
        "id": "fever",
        "label": "Demam >= 38 C",
        "description": "Suhu tubuh terasa panas atau terukur demam.",
        "category": "Tanda umum",
    },
    {
        "id": "high_fever",
        "label": "Demam tinggi >= 39 C",
        "description": "Demam tampak tinggi atau sulit turun.",
        "category": "Tanda umum",
    },
    {
        "id": "irritability",
        "label": "Rewel berlebihan",
        "description": "Bayi sulit ditenangkan atau lebih rewel dari biasanya.",
        "category": "Tanda umum",
    },
    {
        "id": "poor_feeding",
        "label": "Asupan minum menurun",
        "description": "Menyusu atau makan jauh berkurang.",
        "category": "Tanda umum",
    },
    {
        "id": "sleep_disruption",
        "label": "Tidur terganggu",
        "description": "Sering terbangun atau tidur tidak nyenyak.",
        "category": "Tanda umum",
    },
    {
        "id": "cough",
        "label": "Batuk",
        "description": "Batuk kering atau berdahak.",
        "category": "Pernapasan",
    },
    {
        "id": "runny_nose",
        "label": "Pilek / hidung berair",
        "description": "Lendir bening atau hidung tersumbat.",
        "category": "Pernapasan",
    },
    {
        "id": "sneezing",
        "label": "Bersin berulang",
        "description": "Bersin lebih sering dari biasanya.",
        "category": "Pernapasan",
    },
    {
        "id": "wheezing",
        "label": "Mengi",
        "description": "Terdengar bunyi mengi saat bernapas.",
        "category": "Pernapasan",
    },
    {
        "id": "breathing_difficulty",
        "label": "Napas cepat / sesak",
        "description": "Tampak megap-megap atau bernapas lebih berat.",
        "category": "Pernapasan",
    },
    {
        "id": "red_eyes",
        "label": "Mata merah / berair",
        "description": "Mata tampak merah atau berair terus-menerus.",
        "category": "Kulit dan THT",
    },
    {
        "id": "rash",
        "label": "Ruam pada kulit",
        "description": "Ada bintik merah atau ruam menyebar.",
        "category": "Kulit dan THT",
    },
    {
        "id": "ear_tugging",
        "label": "Sering menarik telinga",
        "description": "Bayi memegang atau menarik telinga berulang.",
        "category": "Kulit dan THT",
    },
    {
        "id": "vomiting",
        "label": "Muntah",
        "description": "Muntah berulang atau sulit menahan minum.",
        "category": "Pencernaan",
    },
    {
        "id": "watery_diarrhea",
        "label": "Diare cair",
        "description": "BAB cair lebih sering dari biasanya.",
        "category": "Pencernaan",
    },
    {
        "id": "dehydration_signs",
        "label": "Tanda dehidrasi",
        "description": "Air mata sedikit, popok basah berkurang, mulut kering.",
        "category": "Pencernaan",
    },
]

SYMPTOM_LABELS = {item["id"]: item["label"] for item in SYMPTOM_CATALOG}


@dataclass(frozen=True)
class DiseaseProfile:
    name: str
    summary: str
    symptoms: dict
    advice: list
    reference_hint: str
    minimum_score: int
    required_any: tuple = ()
    required_all: tuple = ()


DISEASE_PROFILES = [
    DiseaseProfile(
        name="Pilek Biasa / Common Cold",
        summary="Infeksi saluran napas atas ringan yang sering menimbulkan pilek, batuk, dan sedikit demam.",
        symptoms={
            "runny_nose": 0.28,
            "cough": 0.24,
            "sneezing": 0.16,
            "fever": 0.12,
            "poor_feeding": 0.10,
            "irritability": 0.10,
        },
        advice=[
            "Pantau cairan, istirahat, dan frekuensi napas.",
            "Bersihkan lendir hidung dengan saline atau alat sedot bila perlu.",
            "Konsultasi bila demam menetap, napas memburuk, atau bayi tampak sangat lemas.",
        ],
        reference_hint="Pola gejala URI ringan.",
        minimum_score=36,
        required_any=("runny_nose", "cough"),
    ),
    DiseaseProfile(
        name="RSV / Bronkiolitis",
        summary="Infeksi virus pernapasan yang pada bayi dapat berkembang dari gejala mirip pilek menjadi mengi atau sesak.",
        symptoms={
            "cough": 0.18,
            "runny_nose": 0.14,
            "wheezing": 0.24,
            "breathing_difficulty": 0.24,
            "poor_feeding": 0.12,
            "fever": 0.08,
        },
        advice=[
            "Amati napas cepat, tarikan dinding dada, dan penurunan minum.",
            "Jaga cairan dan posisi nyaman saat istirahat.",
            "Segera ke fasilitas kesehatan bila muncul sesak, sulit minum, atau aktivitas menurun.",
        ],
        reference_hint="Pola gejala RSV dan bronkiolitis pada bayi.",
        minimum_score=42,
        required_any=("wheezing", "breathing_difficulty"),
    ),
    DiseaseProfile(
        name="Infeksi Telinga Tengah",
        summary="Otitis media sering muncul setelah pilek dan dapat membuat bayi rewel, demam, dan menarik telinga.",
        symptoms={
            "ear_tugging": 0.32,
            "fever": 0.16,
            "irritability": 0.18,
            "sleep_disruption": 0.18,
            "poor_feeding": 0.16,
        },
        advice=[
            "Perhatikan apakah bayi terus memegang telinga atau sulit tidur.",
            "Catat durasi demam dan apakah keluar cairan dari telinga.",
            "Periksa ke dokter bila demam tinggi, keluar cairan, atau keluhan menetap lebih dari 2 hari.",
        ],
        reference_hint="Pola gejala otitis media akut.",
        minimum_score=40,
        required_all=("ear_tugging",),
    ),
    DiseaseProfile(
        name="Campak",
        summary="Campak sering diawali demam tinggi, batuk, pilek, mata merah, lalu ruam yang menyebar.",
        symptoms={
            "high_fever": 0.24,
            "cough": 0.18,
            "runny_nose": 0.16,
            "red_eyes": 0.18,
            "rash": 0.24,
        },
        advice=[
            "Ruam dengan demam tinggi perlu evaluasi medis segera.",
            "Batasi kontak dekat sampai diperiksa tenaga kesehatan.",
            "Segera cari bantuan bila anak tampak sesak, sangat lemas, atau tidak mau minum.",
        ],
        reference_hint="Pola gejala campak pada anak.",
        minimum_score=45,
        required_all=("rash",),
        required_any=("high_fever", "red_eyes", "cough"),
    ),
    DiseaseProfile(
        name="Gastroenteritis / Rotavirus",
        summary="Infeksi pencernaan pada bayi sering memicu diare cair, muntah, demam, dan risiko dehidrasi.",
        symptoms={
            "watery_diarrhea": 0.30,
            "vomiting": 0.22,
            "fever": 0.12,
            "poor_feeding": 0.16,
            "dehydration_signs": 0.20,
        },
        advice=[
            "Prioritaskan cairan dan pantau popok basah atau frekuensi BAK.",
            "Waspadai mulut kering, mata cekung, atau tangis tanpa air mata.",
            "Segera ke fasilitas kesehatan bila muntah terus, diare berat, atau muncul tanda dehidrasi.",
        ],
        reference_hint="Pola diare akut dan risiko dehidrasi pada bayi.",
        minimum_score=42,
        required_any=("watery_diarrhea", "vomiting"),
    ),
]


def get_symptom_groups():
    grouped = defaultdict(list)
    for item in SYMPTOM_CATALOG:
        grouped[item["category"]].append(item)
    return list(grouped.items())


def _confidence_label(score):
    if score >= 80:
        return "Sangat kuat"
    if score >= 65:
        return "Kuat"
    if score >= 50:
        return "Sedang"
    return "Awal"


def _normalize_symptoms(selected_symptoms):
    selected = set(selected_symptoms or [])
    if "high_fever" in selected:
        selected.add("fever")
    return selected


def analyze_case(age_months, selected_symptoms):
    normalized = _normalize_symptoms(selected_symptoms)
    diagnoses = []

    for profile in DISEASE_PROFILES:
        if profile.required_all and not all(item in normalized for item in profile.required_all):
            continue
        if profile.required_any and not any(item in normalized for item in profile.required_any):
            continue

        weighted_total = sum(profile.symptoms.values())
        weighted_hits = sum(weight for symptom, weight in profile.symptoms.items() if symptom in normalized)
        matched_symptoms = [SYMPTOM_LABELS[symptom] for symptom in profile.symptoms if symptom in normalized]
        coverage = len(matched_symptoms) / len(profile.symptoms)
        score = round((((weighted_hits / weighted_total) * 0.8) + (coverage * 0.2)) * 100)

        if score < profile.minimum_score:
            continue

        diagnoses.append(
            {
                "name": profile.name,
                "summary": profile.summary,
                "score": score,
                "confidence_label": _confidence_label(score),
                "matched_symptoms": matched_symptoms,
                "advice": profile.advice,
                "reference_hint": profile.reference_hint,
            }
        )

    diagnoses.sort(key=lambda item: item["score"], reverse=True)
    diagnoses = diagnoses[:3]

    red_flags = []
    if age_months < 3 and "fever" in normalized:
        red_flags.append("Bayi di bawah 3 bulan dengan demam perlu evaluasi medis segera.")
    if "breathing_difficulty" in normalized:
        red_flags.append("Napas cepat atau sesak adalah tanda bahaya yang perlu diperiksa segera.")
    if "dehydration_signs" in normalized:
        red_flags.append("Tanda dehidrasi menunjukkan kebutuhan evaluasi medis dan cairan lebih cepat.")
    if "high_fever" in normalized:
        red_flags.append("Demam tinggi pada bayi atau anak kecil perlu dipantau ketat dan dievaluasi bila menetap.")
    if {"rash", "high_fever"} <= normalized:
        red_flags.append("Ruam disertai demam tinggi perlu penilaian dokter sesegera mungkin.")

    general_advice = [
        "Gunakan hasil ini sebagai skrining awal, bukan diagnosis medis final.",
        "Catat perubahan suhu, asupan minum, frekuensi BAK, dan pola napas.",
        "Segera konsultasi bila gejala memburuk, muncul kejang, atau anak sulit dibangunkan.",
    ]

    selected_labels = [SYMPTOM_LABELS[item] for item in normalized if item in SYMPTOM_LABELS]
    selected_labels.sort()

    if diagnoses:
        headline = f"Kondisi yang paling mendekati: {diagnoses[0]['name']}"
        summary = (
            f"Gejala yang dipilih paling banyak cocok dengan pola {diagnoses[0]['name']}. "
            "Tetap verifikasi dengan tenaga medis, terutama bila ada tanda bahaya."
        )
    else:
        headline = "Belum ada kecocokan yang cukup kuat"
        summary = (
            "Gejala yang dipilih belum cukup spesifik untuk mengarah ke satu pola penyakit. "
            "Tambahkan observasi gejala atau lakukan pemeriksaan medis langsung bila bayi tampak memburuk."
        )

    return {
        "headline": headline,
        "summary": summary,
        "selected_labels": selected_labels,
        "diagnoses": diagnoses,
        "red_flags": red_flags,
        "needs_urgent_care": bool(red_flags),
        "general_advice": general_advice,
        "disclaimer": "Sistem pakar ini bersifat edukatif dan tidak menggantikan pemeriksaan dokter.",
    }
