/* Wusool web client: vanilla JS, no build step. Arabic (RTL) first, English (LTR). */
"use strict";

/* ================================================================ strings */
const I18N = {
  ar: {
    brand: "وصول", tagline: "ذكاء الوصول للرعاية الصحية",
    nav: { overview: "نظرة عامة", access: "خريطة الوصول", planner: "تخطيط المواقع", quality: "جودة البيانات", gov: "المنهجية والحوكمة" },
    lang_btn: "English",
    side_note: "البيانات: تعداد ٢٠٢٢ (الهيئة العامة للإحصاء)، WorldPop، OpenStreetMap. الأزمنة تقديرية لقيادة في طرق خالية، والنتائج أداة تخطيط وليست بيانات رسمية لوزارة الصحة.",
    top_aside: "خط الأساس: تعداد ٢٠٢٢ · شبكة الطرق ٢٠٢٦",
    kpi: ["متوسط زمن الوصول لأقرب مستشفى", "سكان أبعد من ٣٠ دقيقة عن مستشفى", "سكان أبعد من ٦٠ دقيقة", "المستشفيات المرصودة مقابل الرسمية"],
    min: "دقيقة", minutes: (v) => `${v} دقيقة`, people: "نسمة", million: "مليون",
    of_pop: (p) => `${p} من السكان`, completeness: (p) => `اكتمال البيانات ${p}`,
    reg_title: "أولويات المناطق", reg_sub: "نسبة السكان الأبعد من ٣٠ دقيقة عن أقرب مستشفى",
    conf: { high: "ثقة بيانات عالية", medium: "ثقة متوسطة", low: "ثقة منخفضة", unknown: "اكتمال غير معروف" },
    beyond30: (p, n) => `${p} · ${n} نسمة`, mean_k: (m) => `المتوسط ${m} د`,
    plan_it: "خطّط المواقع ←",
    alloc_title: "التوزيع الوطني للمستشفيات الجديدة", alloc_sub: "إذا بُنيت N مستشفيات جديدة، أين تُحدث أكبر أثر؟ يجمع خطط المناطق المقاومة لعدم اليقين ويرتّب المواقع حسب السكان الذين يدخلون نطاق ٣٠ دقيقة",
    alloc_n: "عدد المستشفيات الجديدة", alloc_added: "نسمة تدخل نطاق ٣٠ دقيقة", alloc_share: (p) => `تغلق ${p} من فجوة الوصول الوطنية`,
    alloc_by_region: "التوزيع حسب المنطقة",
    legend_title: "زمن القيادة لأقرب منشأة", bins: ["≤١٠", "٢٠", "٣٠", "٤٥", "٦٠", "+٦٠"], legend_unit: "دقيقة",
    svc: { hospital: "مستشفى", phc: "رعاية أولية", private_clinic: "مجمع/مستوصف خاص", ems: "إسعاف الهلال الأحمر" },
    all_ksa: "كل المملكة", region: "المنطقة", service: "نوع الخدمة",
    cell_title: "خلية سكانية (≈١ كم²)", gov_k: "المحافظة", pop_k: "السكان", visits_k: "الزيارات السنوية المتوقعة", elderly_k: "نسبة ٦٥+", saudi_k: "نسبة السعوديين",
    to_k: (s) => `إلى أقرب ${s}`, click_hint: "اضغط على أي منطقة مأهولة لعرض التفاصيل",
    phc_warn: "تنبيه جودة بيانات: OpenStreetMap يحتوي ٣٨٩ مركز رعاية أولية من أصل ٢٬١٧٧ مركزًا لدى وزارة الصحة (≈١٨٪)، لذلك تبدو فجوات الرعاية الأولية أكبر من الواقع. في التشغيل الفعلي يُربط وصول بسجل المنشآت الرسمي.",
    ems_warn: "محطات الإسعاف مرسومة في OpenStreetMap بشكل أساسي في مكة المكرمة والرياض، لذا الأزمنة خارجهما غير موثوقة.",
    legend_fac: { hospital: "مستشفى قائم", phc: "مركز رعاية أولية قائم", site: "موقع مقترح" },
    pl_title: "مخطِّط المواقع", pl_sub: "يختار أفضل مواقع للمنشآت الجديدة لتعظيم الطلب المغطى ضمن المعيار الزمني، مع اختبار متانة الخطة أمام عدم اليقين",
    pl_k: "عدد المنشآت الجديدة", pl_s: "عدد سيناريوهات عدم اليقين", pl_exact: "تحقق بالحل الأمثل الدقيق (MILP)",
    run: "احسب الخطة", running: "جارٍ الحساب…",
    pl_hint: "المعيار: ٣٠ دقيقة للمستشفى و١٥ دقيقة للرعاية الأولية. كل سيناريو يغيّر الطلب لكل خلية (±٢٥٪) ونمو كل محافظة وسرعة القيادة الفعلية (٧٠–١٠٠٪ من السرعة الحرة).",
    res: ["نسمة تدخل النطاق", "من الفجوة الحالية في المنطقة", "فرق الحل التقريبي عن الأمثل"], res_na: "شغّل التحقق الدقيق", secs: (s) => `${s} ث`,
    rob_title: "متانة الخطة", rob_sub: "الزيارات السنوية المغطاة عبر السيناريوهات: الخطة العادية مقابل الخطة المقاومة",
    rob_cat: ["متوسط السيناريوهات", "أسوأ ٥٪ من السيناريوهات"], nominal: "خطة عادية (سيناريو واحد)", robust: "خطة وصول المقاومة",
    rob_note: (a, b, r) => `الخطة المقاومة تغطي ${a} زيارة إضافية في المتوسط و${b} في أسوأ ٥٪ من السيناريوهات. متوسط فقدها مقارنة بأفضل خطة لكل سيناريو: ${r}.`,
    sites_title: "المواقع المقترحة", sites_sub: "بالترتيب، مع ثبات كل موقع عبر السيناريوهات",
    th: ["#", "المحافظة", "سكان جدد", "زيارات سنوية", "الثبات", "في الخطة العادية"], yes: "نعم", no: "لا",
    no_gap: "لا توجد فجوة وصول في هذه المنطقة ضمن المعيار.",
    q_kpi: ["مستشفيات في وسوم OSM الخام", "مستشفيات بعد التصنيف والتنظيف", "العدد الرسمي (الهيئة العامة للإحصاء ٢٠٢٣)", "سجلات أعيد تصنيفها"],
    q_kpi_sub: ["تضخيم بسبب وسوم خاطئة", "اكتمال وطني ٨٩٪", "جميع القطاعات", "من ٢٬٢٨٤ سجلًا"],
    q_cls_title: "تصنيف المنشآت الصحية", q_cls_sub: "عينة اختبار من ١٥٠ سجلًا صُنّفت يدويًا بعد تجميد القواعد",
    q_cls_note: "النموذج يتعلم من القواعد كإشراف ضعيف (n-grams حرفية للأسماء العربية والإنجليزية + الوسوم) ويعمّم على أسماء لا تلتقطها القواعد مثل العلامات التجارية والكتابة اللاتينية. عيّنة التطوير (٣٠٠ سجل) أعطت أرقامًا أعلى للقواعد لأنها كُتبت عليها، فالمعتمد هو عيّنة الاختبار.",
    cls_cols: ["الطريقة", "الدقة", "Macro-F1", "F1 مستشفى", "F1 رعاية أولية"],
    methods: { raw_osm_tags: "وسوم OSM الخام", keyword_rules: "قواعد الكلمات", weakly_supervised_classifier: "نموذج الإشراف الضعيف", hybrid_rules_then_classifier: "وصول (هجين)" },
    q_comp_title: "اكتمال بيانات المستشفيات", q_comp_sub: "OpenStreetMap بعد التنظيف مقابل العدد الرسمي للمناطق المتاحة في نشرة ٢٠٢٣",
    osm: "OSM بعد التنظيف", official: "رسمي ٢٠٢٣",
    q_ex_title: "أمثلة على التصحيح", q_ex_sub: "سجلات موسومة amenity=hospital وأعاد وصول تصنيفها",
    cat: { hospital: "مستشفى", phc: "رعاية أولية", private_clinic: "مجمع/مستوصف خاص", pharmacy: "صيدلية", ems: "إسعاف", other: "أخرى" },
    arch: "كيف يعمل وصول",
    arch_items: [
      "الطلب: توزيع WorldPop بدقة ١٠٠ م يُجمع في خلايا ≈١ كم² ويُعاير على تعداد ٢٠٢٢ لكل محافظة، ثم يُحوَّل إلى زيارات سنوية حسب العمر والجنسية (معدلات المسح الصحي ٢٠٢٤).",
      "المنشآت: ٢٬٢٨٤ سجلًا من OpenStreetMap يعاد تصنيفها بنموذج إشراف ضعيف ثنائي اللغة، مع إزالة التكرار، ومقارنة الاكتمال بالأرقام الرسمية.",
      "الشبكة: ١٫٤ مليون عقدة و٥٣٠ ألف كم من الطرق القابلة للقيادة من OpenStreetMap، بسرعات حسب تصنيف الطريق وحدود السرعة.",
      "الوصول: خوارزمية Dijkstra متعددة المصادر تحسب زمن القيادة من كل خلية لأقرب منشأة من كل نوع.",
      "التحسين: مسألة التغطية القصوى (MCLP) تُحل بخوارزمية جشعة كسولة بضمان (١−١/e) وتُتحقق بالحل الأمثل عبر MILP، ثم تقريب متوسط العيّنات على سيناريوهات عدم اليقين لاختيار خطة مقاومة."],
    pdpl: "حماية البيانات (PDPL) والحوكمة",
    pdpl_items: [
      "لا بيانات شخصية: الطلب مجمّع على خلايا ≈١ كم² من إحصاءات منشورة، ولا يُعرض أي سجل لفرد أو مريض.",
      "عند الربط ببيانات زيارات فعلية من التجمعات الصحية تُجمَّع داخل بيئة الجهة قبل الدخول للنموذج (تقليل البيانات)، مع حد أدنى للخلية.",
      "واجهة API بمفتاح اختياري وسجل تدقيق تشغيلي، دون ملفات تعريف ارتباط أو أدوات تتبع.",
      "قابل للاستضافة داخل المملكة (Docker) وفق متطلبات توطين البيانات لمكتب إدارة البيانات الوطنية.",
      "كل رقم معروض مصنّف: مُقاس من بيانات، أو افتراض قابل للتعديل، مع المصدر والترخيص."],
    sources: "مصادر البيانات والتراخيص", src_cols: ["المصدر", "الاستخدام", "الترخيص"],
    limits: "حدود معروفة",
    limits_items: [
      "سرعات القيادة حرة دون ازدحام؛ تعالج السيناريوهات ذلك بعامل سرعة ٧٠–١٠٠٪ لكن لا تحل محل بيانات حركة فعلية.",
      "الشبكة غير موجّهة (لا تُحتسب الطرق ذات الاتجاه الواحد)، وهذا يؤثر بثوانٍ لا بدقائق على مستوى التخطيط.",
      "بيانات الرعاية الأولية في OSM غير مكتملة (≈١٨٪)؛ نتائجها توضيحية حتى الربط بالسجل الرسمي.",
      "لا تتوفر سعة المستشفيات (عدد الأسرة) لكل منشأة، فالنموذج يقيس الوصول الجغرافي لا الازدحام داخل المنشأة.",
      "عيّنات التقييم صنّفها مطوّر المشروع من الاسم والوسوم، ويُنصح بمراجعتها من مختص."],
  },
  en: {
    brand: "Wusool", tagline: "Healthcare access intelligence",
    nav: { overview: "Overview", access: "Access map", planner: "Site planner", quality: "Data quality", gov: "Method & governance" },
    lang_btn: "العربية",
    side_note: "Data: 2022 Census (GASTAT), WorldPop, OpenStreetMap. Drive times are free-flow estimates; results are a planning tool, not official MOH statistics.",
    top_aside: "Baseline: Census 2022 · road network 2026",
    kpi: ["Mean drive time to nearest hospital", "People beyond 30 min of a hospital", "People beyond 60 min", "Hospitals mapped vs official"],
    min: "min", minutes: (v) => `${v} min`, people: "people", million: "million",
    of_pop: (p) => `${p} of the population`, completeness: (p) => `${p} data completeness`,
    reg_title: "Regional priorities", reg_sub: "Share of residents more than 30 minutes from the nearest hospital",
    conf: { high: "High data confidence", medium: "Medium confidence", low: "Low confidence", unknown: "Completeness unknown" },
    beyond30: (p, n) => `${p} · ${n} people`, mean_k: (m) => `mean ${m} min`,
    plan_it: "Plan sites →",
    alloc_title: "National allocation of new hospitals", alloc_sub: "If N new hospitals are built, where do they matter most? Merges every region's robust plan and ranks sites by residents brought within 30 minutes",
    alloc_n: "New hospitals", alloc_added: "people brought within 30 minutes", alloc_share: (p) => `closes ${p} of the national access gap`,
    alloc_by_region: "By region",
    legend_title: "Drive time to nearest facility", bins: ["≤10", "20", "30", "45", "60", "60+"], legend_unit: "minutes",
    svc: { hospital: "Hospital", phc: "Primary care", private_clinic: "Private polyclinic", ems: "Red Crescent EMS" },
    all_ksa: "All of Saudi Arabia", region: "Region", service: "Service",
    cell_title: "Population cell (≈1 km²)", gov_k: "Governorate", pop_k: "Population", visits_k: "Expected visits / year", elderly_k: "Aged 65+", saudi_k: "Saudi nationals",
    to_k: (s) => `to nearest ${s.toLowerCase()}`, click_hint: "Click any populated area for details",
    phc_warn: "Data-quality warning: OpenStreetMap holds 389 primary-care centres against 2,177 run by the Ministry of Health (≈18%), so primary-care gaps look larger than they are. In production Wusool connects to the official facility register.",
    ems_warn: "EMS stations are mapped in OpenStreetMap mainly in Makkah and Riyadh; times elsewhere are not reliable.",
    legend_fac: { hospital: "Existing hospital", phc: "Existing PHC centre", site: "Proposed site" },
    pl_title: "Site planner", pl_sub: "Chooses the best locations for new facilities to maximise demand inside the access standard, and stress-tests the plan under uncertainty",
    pl_k: "New facilities", pl_s: "Uncertainty scenarios", pl_exact: "Verify against exact optimum (MILP)",
    run: "Compute plan", running: "Computing…",
    pl_hint: "Standard: 30 minutes for hospitals, 15 for primary care. Each scenario perturbs cell demand (±25%), governorate growth and real driving speed (70–100% of free flow).",
    res: ["people brought within standard", "of the region's current gap", "greedy vs exact optimum"], res_na: "run exact check", secs: (s) => `${s} s`,
    rob_title: "Plan robustness", rob_sub: "Annual visits covered across scenarios: nominal plan vs robust plan",
    rob_cat: ["Scenario mean", "Worst 5% of scenarios"], nominal: "Nominal plan (one scenario)", robust: "Wusool robust plan",
    rob_note: (a, b, r) => `The robust plan covers ${a} more visits on average and ${b} more in the worst 5% of scenarios. Its mean shortfall against the best plan for each scenario: ${r}.`,
    sites_title: "Proposed sites", sites_sub: "In order, with each site's stability across scenarios",
    th: ["#", "Governorate", "New people", "Visits / yr", "Stability", "In nominal plan"], yes: "Yes", no: "No",
    no_gap: "No access gap in this region under the standard.",
    q_kpi: ["Hospitals in raw OSM tags", "Hospitals after classification", "Official count (GASTAT 2023)", "Records reclassified"],
    q_kpi_sub: ["inflated by mis-tagging", "89% national completeness", "all sectors", "of 2,284 records"],
    q_cls_title: "Health-facility classification", q_cls_sub: "150-record holdout, hand-labelled after the rules were frozen",
    q_cls_note: "The classifier learns from the rules as weak supervision (character n-grams over Arabic and English names plus tags) and generalises to names the rules miss, such as brands and transliterations. The 300-record development sample favours the rules because they were written against it, so the holdout is the number to trust.",
    cls_cols: ["Method", "Accuracy", "Macro-F1", "Hospital F1", "PHC F1"],
    methods: { raw_osm_tags: "Raw OSM tags", keyword_rules: "Keyword rules", weakly_supervised_classifier: "Weakly supervised classifier", hybrid_rules_then_classifier: "Wusool (hybrid)" },
    q_comp_title: "Hospital data completeness", q_comp_sub: "OpenStreetMap after cleaning vs the official count, for regions legible in the 2023 bulletin",
    osm: "OSM after cleaning", official: "Official 2023",
    q_ex_title: "Correction examples", q_ex_sub: "Records tagged amenity=hospital that Wusool reclassified",
    cat: { hospital: "Hospital", phc: "Primary care", private_clinic: "Private polyclinic", pharmacy: "Pharmacy", ems: "EMS", other: "Other" },
    arch: "How Wusool works",
    arch_items: [
      "Demand: WorldPop 100 m population is summed into ≈1 km² cells and calibrated to each governorate's 2022 Census total, then converted to annual visits by age and nationality (2024 health-survey rates).",
      "Facilities: 2,284 OpenStreetMap records are reclassified by a bilingual weakly supervised model, deduplicated and checked against official counts.",
      "Network: 1.4 million nodes and 530,000 km of drivable OpenStreetMap roads, with speeds by road class and posted limits.",
      "Access: multi-source Dijkstra gives the drive time from every cell to the nearest facility of each class.",
      "Optimisation: the Maximal Covering Location Problem is solved by lazy greedy with a (1−1/e) guarantee and verified by an exact MILP, then a sample-average approximation over uncertainty scenarios picks a robust plan."],
    pdpl: "Data protection (PDPL) and governance",
    pdpl_items: [
      "No personal data: demand is aggregated to ≈1 km² cells from published statistics; no individual or patient record is shown.",
      "When connected to real visit data from health clusters, aggregation happens inside the client's environment before the model (data minimisation), with a minimum cell size.",
      "API with optional key and an operational audit log; no cookies or trackers.",
      "Deployable in-Kingdom (Docker) in line with NDMO data-residency requirements.",
      "Every figure shown is labelled as measured from data or as an editable assumption, with source and licence."],
    sources: "Data sources and licences", src_cols: ["Source", "Use", "Licence"],
    limits: "Known limitations",
    limits_items: [
      "Speeds are free-flow; the scenarios apply a 70–100% speed factor but do not replace real traffic data.",
      "The network is undirected (one-way streets ignored), which shifts times by seconds, not minutes, at planning scale.",
      "Primary-care data in OSM is incomplete (≈18%); those results are illustrative until linked to the official register.",
      "Per-hospital capacity (beds) is not available, so the model measures geographic access, not crowding inside facilities.",
      "Evaluation samples were labelled by the project developer from names and tags and should be reviewed by a domain expert."],
  },
};
const SOURCES = [
  ["GASTAT Census 2022 — population by governorate, age, sex, nationality (via KAPSARC)", { ar: "مستوى السكان وتركيبتهم لكل محافظة", en: "Population level and structure per governorate" }, "Public domain"],
  ["GASTAT Healthcare Statistics 2024 · Establishments & Workforce 2023", { ar: "معدلات الزيارات، والعدد الرسمي للمستشفيات", en: "Visit rates; official hospital counts" }, "GASTAT open publication"],
  ["WorldPop 2020 constrained, 100 m (University of Southampton)", { ar: "التوزيع المكاني للسكان", en: "Spatial pattern of population" }, "CC BY 4.0"],
  ["OpenStreetMap via Geofabrik (GCC extract) and HOT/HDX health facilities", { ar: "شبكة الطرق والمنشآت الصحية", en: "Road network and health facilities" }, "ODbL 1.0"],
  ["geoBoundaries ADM1/ADM2 · Natural Earth 1:50m", { ar: "حدود المناطق والمحافظات والدول", en: "Region, governorate and country boundaries" }, "ODbL / CC BY-SA 2.0 / public domain"],
];
const PAGES = [["overview", "grid"], ["access", "map"], ["planner", "target"], ["quality", "check"], ["gov", "shield"]];
const BIN_EDGES = [10, 20, 30, 45, 60];
const RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#1c5cab", "#0d366b"];
const C_NOMINAL = "#eb6834", C_ROBUST = "#2a78d6", C_OFFICIAL = "#898781";
const ICON = {
  grid: '<rect x="3.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.5"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.5"/><rect x="13.5" y="13.5" width="7" height="7" rx="1.5"/>',
  map: '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6z"/><path d="M9 4v14M15 6v14"/>',
  target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1" fill="currentColor"/>',
  check: '<path d="M4 7h10M4 12h7M4 17h6"/><path d="m14 15.5 2.5 2.5L21 13"/>',
  shield: '<path d="M12 3 4.5 6v6c0 4.4 3.2 8.2 7.5 9 4.3-.8 7.5-4.6 7.5-9V6z"/><path d="m8.8 12 2.3 2.3 4.2-4.6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5h4"/>',
  people: '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.6-3.6 3-5.6 6-5.6s5.4 2 6 5.6"/><circle cx="17" cy="9" r="2.5"/><path d="M16.5 14.6c2.5.2 4 1.9 4.5 4.9"/>',
  far: '<path d="M12 21.5s7-6.2 7-11.8a7 7 0 1 0-14 0c0 5.6 7 11.8 7 11.8z"/><path d="M12 7v3.5l2 1.5"/>',
  hosp: '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M12 8v8M8 12h8"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.4 2.6 3.7 5.6 3.7 9s-1.3 6.4-3.7 9c-2.4-2.6-3.7-5.6-3.7-9S9.6 5.6 12 3z"/>',
  chev: '<path d="m9 6 6 6-6 6"/>',
};
const icon = (n, cls = "") => `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[n] || ""}</svg>`;

/* ================================================================ state & helpers */
const S = {
  lang: "ar", page: "overview", geo: null, summary: null, grids: {}, facilities: null, quality: null,
  svc: "hospital", accRegion: "", plRegion: "hail", plSvc: "hospital", plan: null, allocN: 12, sel: null,
};
const $ = (s) => document.querySelector(s);
const T = (k) => I18N[S.lang][k];
const AR = () => S.lang === "ar";
const loc = () => (AR() ? "ar-SA" : "en-US");
const nm = (o) => (AR() ? o.name_ar : o.name_en);
const N = (v, d = 0) => new Intl.NumberFormat(loc(), { maximumFractionDigits: d, minimumFractionDigits: d }).format(v);
const P = (p, d = 0) => new Intl.NumberFormat(loc(), { style: "percent", maximumFractionDigits: d, minimumFractionDigits: d }).format(p);
const big = (v) => (v >= 1e6 ? `${N(v / 1e6, 1)} ${T("million")}` : N(v));
const api = (p) => fetch(p).then((r) => { if (!r.ok) throw new Error(p + " " + r.status); return r.json(); });
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const binOf = (m) => { let i = 0; while (i < BIN_EDGES.length && m > BIN_EDGES[i]) i++; return i; };
const regionMeta = (k) => S.geo.regions.find((r) => r.key === k);
function svgEl(tag, attrs = {}, parent) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
async function grid(svc) {
  if (!S.grids[svc]) {
    const g = await api(`/api/grid?service=${svc}`);
    g.key = new Map();
    for (let i = 0; i < g.n; i++) g.key.set(Math.floor(g.lon[i] * 100 + 1e-6) * 4000 + Math.floor(g.lat[i] * 100 + 1e-6), i);
    g.pos = new Map(g.id.map((id, i) => [id, i]));
    S.grids[svc] = g;
  }
  return S.grids[svc];
}

/* ================================================================ map */
const PROJ = { lon0: 32.5, lat0: 34, k: 30, c: Math.cos((24 * Math.PI) / 180) };
const px = (lon, lat) => [(lon - PROJ.lon0) * PROJ.c * PROJ.k, (PROJ.lat0 - lat) * PROJ.k];
const unpx = (x, y) => [x / (PROJ.c * PROJ.k) + PROJ.lon0, PROJ.lat0 - y / PROJ.k];
const BASE_VB = [32, 36, 650, 545];
let PATHS = null;
function buildPaths() {
  const ring = (r) => "M" + r.map(([lo, la]) => px(lo, la).map((v) => v.toFixed(1)).join(",")).join("L") + "Z";
  PATHS = {
    countries: S.geo.countries.map((c) => ({ ...c, d: c.rings.map(ring).join("") })),
    regions: S.geo.regions.map((r) => ({ ...r, d: r.rings.map(ring).join("") })),
  };
}
function regionVB(key, pad = 0.35) {
  const r = regionMeta(key);
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  r.rings.forEach((ring) => ring.forEach(([lo, la]) => { const [x, y] = px(lo, la); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }));
  const w = x1 - x0, h = y1 - y0, p = pad * Math.max(w, h) * 0.3;
  return [x0 - p, y0 - p, w + 2 * p, h + 2 * p];
}
/** Raster of population cells coloured by `colorAt(i)` (null = skip), restricted to the view box. */
function cellImage(g, vb, colorAt, maxW = 1500) {
  const scale = Math.min(maxW / vb[2], 12);
  const W = Math.ceil(vb[2] * scale), H = Math.ceil(vb[3] * scale);
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d");
  const minPx = vb[2] > 300 ? 2.2 : 1; // national view: keep 1 km cells visible
  const cw = Math.max(minPx, 0.01 * PROJ.c * PROJ.k * scale), ch = Math.max(minPx, 0.01 * PROJ.k * scale);
  const [lo0, la1] = unpx(vb[0], vb[1]), [lo1, la0] = unpx(vb[0] + vb[2], vb[1] + vb[3]);
  for (let i = 0; i < g.n; i++) {
    const lo = g.lon[i], la = g.lat[i];
    if (lo < lo0 - 0.02 || lo > lo1 + 0.02 || la < la0 - 0.02 || la > la1 + 0.02) continue;
    const c = colorAt(i);
    if (!c) continue;
    const [x, y] = px(lo - 0.005, la + 0.005);
    ctx.fillStyle = c;
    ctx.fillRect((x - vb[0]) * scale, (y - vb[1]) * scale, Math.ceil(cw), Math.ceil(ch));
  }
  return cv.toDataURL();
}
/** o: {vb, g, colorAt, facilities:[{lon,lat,kind}], sites:[{lon,lat,rank,r}], highlight, onCell, legend, tip} */
function drawMap(host, o) {
  host.innerHTML = "";
  const vb = o.vb || BASE_VB;
  const svg = svgEl("svg", { class: "map", viewBox: vb.join(" "), preserveAspectRatio: "xMidYMid meet", role: "img", "aria-label": T("legend_title") }, host);
  const rect = svg.getBoundingClientRect(), Wp = rect.width || 800, Hp = rect.height || 560;
  const u = Math.max(vb[2] / Wp, vb[3] / Hp);
  const vis = [vb[0] - (Wp * u - vb[2]) / 2, vb[1] - (Hp * u - vb[3]) / 2, Wp * u, Hp * u];
  svgEl("rect", { x: vis[0] - 50, y: vis[1] - 50, width: vis[2] + 100, height: vis[3] + 100, fill: "#d4e3e7" }, svg);
  PATHS.countries.forEach((c) => { if (c.iso !== "SAU") svgEl("path", { d: c.d, fill: "#efeee9", stroke: "#d5d3cb", "stroke-width": 0.6 * u }, svg); });
  PATHS.regions.forEach((r) => svgEl("path", { d: r.d, fill: "#faf8f2", stroke: "none" }, svg));
  if (o.g) {
    const pad = 4 * u;
    svgEl("image", { href: cellImage(o.g, vis, o.colorAt), x: vis[0], y: vis[1], width: vis[2], height: vis[3], preserveAspectRatio: "none" }, svg);
    void pad;
  }
  PATHS.regions.forEach((r) => svgEl("path", { d: r.d, fill: "none", stroke: r.key === o.highlight ? "#084753" : "#8fa6ab", "stroke-width": (r.key === o.highlight ? 2 : 0.8) * u }, svg));
  (o.facilities || []).forEach((f) => {
    const [x, y] = px(f.lon, f.lat), s = (f.kind === "hospital" ? 4.2 : 3.2) * u;
    if (f.kind === "hospital") svgEl("rect", { x: x - s, y: y - s, width: 2 * s, height: 2 * s, rx: s * 0.35, fill: "#17201b", stroke: "#fff", "stroke-width": 1.2 * u }, svg);
    else svgEl("circle", { cx: x, cy: y, r: s, fill: "#17201b", stroke: "#fff", "stroke-width": 1.2 * u }, svg);
  });
  (o.sites || []).forEach((s) => {
    const [x, y] = px(s.lon, s.lat), r = (s.r || 9) * u;
    svgEl("circle", { cx: x, cy: y, r: r + 2 * u, fill: "#fff" }, svg);
    svgEl("circle", { cx: x, cy: y, r, fill: C_NOMINAL }, svg);
    const t = svgEl("text", { x, y: y + r * 0.38, "text-anchor": "middle", "font-size": r * 1.05, "font-weight": 800, fill: "#fff" }, svg);
    t.textContent = N(s.rank);
  });
  if (o.labels) PATHS.regions.forEach((r) => {
    const [x, y] = px(...r.label);
    const t = svgEl("text", { x, y, "text-anchor": "middle", "font-size": 11 * u, "font-weight": 700, fill: "#33433f", stroke: "#faf8f2", "stroke-width": 3 * u, "paint-order": "stroke" }, svg);
    t.textContent = nm(r);
  });
  if (o.legend !== false) {
    const lg = document.createElement("div"); lg.className = "map-legend";
    lg.innerHTML = `<b>${T("legend_title")}</b><div class="ramp-legend"><div class="bins">${RAMP.map((c) => `<i style="background:${c}"></i>`).join("")}</div>
      <div class="lbls">${T("bins").map((b) => `<span>${b}</span>`).join("")}</div><div class="note" style="margin:2px 0 0">${T("legend_unit")}</div></div>
      ${o.legendExtra || ""}`;
    host.appendChild(lg);
  }
  if (o.g) {
    const tip = document.createElement("div"); tip.className = "tooltip"; host.appendChild(tip);
    const toLL = (ev) => { const pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY; const q = pt.matrixTransform(svg.getScreenCTM().inverse()); return unpx(q.x, q.y); };
    const find = (ev) => { const [lo, la] = toLL(ev); return o.g.key.get(Math.floor(lo * 100) * 4000 + Math.floor(la * 100)); };
    svg.addEventListener("mousemove", (ev) => {
      const i = find(ev);
      if (i === undefined) { tip.style.display = "none"; return; }
      const hr = host.getBoundingClientRect();
      tip.innerHTML = o.tip ? o.tip(i) : `<b>${N(o.g.minutes[i], 0)} ${T("min")}</b> ${T("to_k")(T("svc")[o.g.service])}<br>${N(o.g.population[i])} ${T("people")}`;
      tip.style.display = "block";
      const x = ev.clientX - hr.left, y = ev.clientY - hr.top;
      tip.style.left = (x > hr.width * 0.65 ? x - 230 : x + 16) + "px"; tip.style.top = y + 14 + "px";
    });
    svg.addEventListener("mouseleave", () => (tip.style.display = "none"));
    if (o.onCell) svg.addEventListener("click", (ev) => { const [lo, la] = toLL(ev); o.onCell(lo, la, find(ev)); });
  }
  return svg;
}
const timeColor = (g) => (i) => RAMP[binOf(g.minutes[i])];

/* ================================================================ charts */
function groupedBars(el, { cats, series, yFmt, H = 280 }) {
  el.innerHTML = "";
  const W = el.clientWidth || 560, m = { l: 64, r: 12, t: 12, b: 46 };
  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, height: H }, el);
  const max = Math.max(...series.flatMap((s) => s.values)) * 1.1 || 1;
  const step = niceStep(max / 4), yMax = Math.ceil(max / step) * step;
  const Y = (v) => H - m.b - (v / yMax) * (H - m.t - m.b);
  for (let v = 0; v <= yMax + 1e-9; v += step) {
    svgEl("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), stroke: v ? "#ecebe6" : "#c9cbc5" }, svg);
    const t = svgEl("text", { x: m.l - 8, y: Y(v) + 4, "text-anchor": "end", "font-size": 12, fill: "#6b716c" }, svg); t.textContent = yFmt(v);
  }
  const gw = (W - m.l - m.r) / cats.length, bw = Math.min(56, (gw * 0.62) / series.length);
  const tip = document.createElement("div"); tip.className = "tooltip"; el.appendChild(tip);
  cats.forEach((c, ci) => {
    const x0 = m.l + gw * ci + (gw - bw * series.length - 2 * (series.length - 1)) / 2;
    series.forEach((s, si) => {
      const v = s.values[ci], x = x0 + si * (bw + 2), y = Y(v), h = Y(0) - y;
      const r = Math.min(4, h / 2);
      const d = `M${x},${Y(0)}V${y + r}Q${x},${y} ${x + r},${y}H${x + bw - r}Q${x + bw},${y} ${x + bw},${y + r}V${Y(0)}Z`;
      const bar = svgEl("path", { d, fill: s.color }, svg);
      const hit = svgEl("rect", { x: x - 2, y: m.t, width: bw + 4, height: H - m.t - m.b, fill: "transparent" }, svg);
      const show = (ev) => {
        bar.setAttribute("opacity", 0.85);
        tip.innerHTML = `<b>${esc(s.name)}</b><br>${esc(c)}: ${yFmt(v, true)}`; tip.style.display = "block";
        const rr = el.getBoundingClientRect(); tip.style.left = Math.min(ev.clientX - rr.left + 12, rr.width - 200) + "px"; tip.style.top = "8px";
      };
      hit.addEventListener("mousemove", show);
      hit.addEventListener("mouseleave", () => { bar.setAttribute("opacity", 1); tip.style.display = "none"; });
    });
    // wrap long category names onto two lines so neighbours never collide
    const words = String(c).split(" "), lines = words.length > 1 && c.length > 9 ? [words.slice(0, Math.ceil(words.length / 2)).join(" "), words.slice(Math.ceil(words.length / 2)).join(" ")] : [c];
    lines.forEach((ln, li) => { const t = svgEl("text", { x: m.l + gw * ci + gw / 2, y: H - m.b + 16 + li * 14, "text-anchor": "middle", "font-size": 12, fill: "#4c5650" }, svg); t.textContent = ln; });
  });
}
function niceStep(x) { const p = 10 ** Math.floor(Math.log10(x || 1)), f = x / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; }
function legend(el, items) { el.innerHTML = items.map((i) => `<span><i class="box" style="background:${i.color}"></i>${esc(i.name)}</span>`).join(""); }

/* ================================================================ shell */
function renderShell() {
  const html = document.documentElement;
  html.lang = S.lang; html.dir = AR() ? "rtl" : "ltr";
  document.title = AR() ? "وصول | ذكاء الوصول للرعاية الصحية" : "Wusool | Healthcare Access Intelligence";
  document.querySelectorAll("[data-i18n]").forEach((el) => { const v = T(el.dataset.i18n); if (typeof v === "string") el.textContent = v; });
  $("#langBtn").innerHTML = icon("globe") + `<span>${T("lang_btn")}</span>`;
  $("#langBtn svg").style.cssText = "width:18px;height:18px";
  $("#nav").innerHTML = PAGES.map(([k, ic]) => `<button class="${S.page === k ? "on" : ""}" data-p="${k}">${icon(ic)}<span>${T("nav")[k]}</span></button>`).join("");
  $("#nav").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => go(b.dataset.p)));
  $("#pageTitle").textContent = T("nav")[S.page];
  $("#topAside").textContent = T("top_aside");
  document.querySelectorAll(".page").forEach((p) => p.classList.toggle("on", p.id === "p-" + S.page));
}
function go(page) {
  S.page = page;
  if (location.hash !== "#" + page) history.replaceState(null, "", "#" + page);
  renderShell(); renderPage(); window.scrollTo({ top: 0 });
}
function renderPage() {
  ({ overview: renderOverview, access: renderAccess, planner: renderPlanner, quality: renderQuality, gov: renderGov })[S.page]();
}

/* ================================================================ overview */
async function renderOverview() {
  const nat = S.summary.national;
  const kp = [
    [N(nat.mean_min_hospital, 1) + " " + T("min"), T("kpi")[0], "", "clock"],
    [big(nat.pop_beyond_30_hospital), T("kpi")[1], T("of_pop")(P(nat.share_beyond_30_hospital, 1)), "people"],
    [P(nat.share_beyond_60_hospital, 1), T("kpi")[2], `${big(nat.population * nat.share_beyond_60_hospital)} ${T("people")}`, "far"],
    [`${N(nat.hospitals_osm)} / ${N(nat.hospitals_gastat_2023)}`, T("kpi")[3], T("completeness")(P(nat.hospitals_osm / nat.hospitals_gastat_2023)), "hosp"],
  ];
  $("#kpis").innerHTML = kp.map(([v, l, s, ic]) => `<div class="card kpi"><div><div class="v tnum">${v}</div><div class="l">${l}</div>${s ? `<div class="s">${s}</div>` : ""}</div>${icon(ic, "ic-green")}</div>`).join("");
  const regs = [...S.summary.regions].sort((a, b) => b.share_beyond_30_hospital - a.share_beyond_30_hospital);
  const mx = regs[0].share_beyond_30_hospital;
  $("#regList").innerHTML = regs.map((r) => `<div class="prio-item reg-item" data-r="${r.region}">
      <div class="row"><span class="nm">${esc(nm(r))}</span><span class="conf ${r.data_confidence}">${T("conf")[r.data_confidence]}</span></div>
      <div class="bar"><i style="width:${(100 * r.share_beyond_30_hospital) / mx}%"></i></div>
      <div class="meta"><span class="tnum">${T("beyond30")(P(r.share_beyond_30_hospital, 1), N(r.pop_beyond_30_hospital))}</span><span class="tnum">${T("mean_k")(N(r.mean_min_hospital, 1))}</span></div></div>`).join("");
  $("#regList").querySelectorAll(".reg-item").forEach((e) => e.addEventListener("click", () => { S.plRegion = e.dataset.r; S.plSvc = "hospital"; S.plan = null; go("planner"); }));
  const g = await grid("hospital");
  drawMap($("#ovMap"), { g, colorAt: timeColor(g), labels: true });
  renderAllocation();
}
async function renderAllocation() {
  const n = S.allocN;
  $("#allocN").value = n; $("#allocNLbl").textContent = N(n);
  const a = await api(`/api/allocation?n=${n}`);
  if (S.allocN !== n) return;
  const g = await grid("hospital");
  const mx = Math.max(...a.sites.map((s) => s.added_population));
  drawMap($("#allocMap"), { g, colorAt: (i) => (g.minutes[i] > 30 ? RAMP[binOf(g.minutes[i])] : "#e4e9ef"), legend: false,
    sites: a.sites.map((s, i) => ({ ...s, rank: i + 1, r: 6 + 6 * Math.sqrt(s.added_population / mx) })) });
  $("#allocAdded").textContent = N(a.added_population);
  $("#allocAddedSub").textContent = `${T("alloc_added")} · ${T("alloc_share")(P(a.added_population / a.pop_beyond_standard_before, 1))}`;
  const by = Object.entries(a.by_region).sort((x, y) => y[1] - x[1]);
  $("#allocList").innerHTML = by.map(([k, v]) => `<li><span>${esc(nm(regionMeta(k)))}</span><b>${N(v)}</b></li>`).join("");
}

/* ================================================================ access map */
async function renderAccess() {
  const svcs = ["hospital", "phc", "private_clinic", "ems"];
  $("#svcSeg").innerHTML = svcs.map((s) => `<button class="${S.svc === s ? "on" : ""}" data-s="${s}">${T("svc")[s]}</button>`).join("");
  $("#svcSeg").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { S.svc = b.dataset.s; S.sel = null; renderAccess(); }));
  const sel = $("#regionSel");
  sel.innerHTML = `<option value="">${T("all_ksa")}</option>` + S.summary.regions.map((r) => `<option value="${r.region}" ${S.accRegion === r.region ? "selected" : ""}>${esc(nm(r))}</option>`).join("");
  sel.onchange = () => { S.accRegion = sel.value; S.sel = null; renderAccess(); };
  const note = $("#accNote");
  note.style.display = S.svc === "phc" || S.svc === "ems" ? "block" : "none";
  note.textContent = S.svc === "phc" ? T("phc_warn") : S.svc === "ems" ? T("ems_warn") : "";
  const g = await grid(S.svc);
  const vb = S.accRegion ? regionVB(S.accRegion) : BASE_VB;
  const facs = S.svc === "hospital" || S.svc === "phc"
    ? S.facilities.filter((f) => f.category === S.svc && (!S.accRegion || f.region === S.accRegion)).map((f) => ({ ...f, kind: f.category })) : [];
  const legendExtra = facs.length ? `<div class="dotleg"><span><i style="background:#17201b;border-radius:3px"></i>${T("legend_fac")[S.svc]}</span></div>` : "";
  drawMap($("#accMap"), { vb, g, colorAt: timeColor(g), facilities: facs, highlight: S.accRegion, labels: !S.accRegion, legendExtra,
    onCell: (lo, la, i) => { if (i !== undefined) showCell(g.lon[i], g.lat[i]); } });
  if (S.sel) showCell(S.sel[0], S.sel[1]);
  else { const box = document.createElement("div"); box.className = "info"; box.innerHTML = `<div class="sub">${T("click_hint")}</div>`; $("#accMap").appendChild(box); }
}
async function showCell(lon, lat) {
  S.sel = [lon, lat];
  const c = await api(`/api/cell?lon=${lon}&lat=${lat}`);
  const host = $("#accMap");
  host.querySelector(".info")?.remove();
  if (!c.found) return;
  const box = document.createElement("div"); box.className = "info";
  const row = (k, v) => `<div class="rowi"><span class="k">${k}</span><span class="v tnum">${v}</span></div>`;
  const mins = ["hospital", "phc", "private_clinic"].map((s) => row(T("to_k")(T("svc")[s]), `${N(c.minutes[s], 0)} ${T("min")}`)).join("");
  box.innerHTML = `<div class="head">${icon("people")}<span style="font-size:18px">${T("cell_title")}</span></div>
    ${row(T("region"), esc(nm(regionMeta(c.region))))}${row(T("gov_k"), `<bdi>${esc(c.governorate)}</bdi>`)}
    ${row(T("pop_k"), N(c.population))}${row(T("visits_k"), N(c.annual_visits))}
    ${row(T("elderly_k"), P(c.elderly_share, 1))}${row(T("saudi_k"), P(c.saudi_share, 0))}${mins}`;
  host.appendChild(box);
}

/* ================================================================ planner */
async function renderPlanner() {
  const sel = $("#plRegion");
  sel.innerHTML = S.summary.regions.map((r) => `<option value="${r.region}" ${S.plRegion === r.region ? "selected" : ""}>${esc(nm(r))}</option>`).join("");
  sel.onchange = () => { S.plRegion = sel.value; S.plan = null; runPlan(); };
  $("#plSvc").innerHTML = ["hospital", "phc"].map((s) => `<button class="${S.plSvc === s ? "on" : ""}" data-s="${s}">${T("svc")[s]}</button>`).join("");
  $("#plSvc").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { S.plSvc = b.dataset.s; S.plan = null; renderPlanner(); }));
  const k = $("#plK"), s = $("#plS");
  const lbl = () => { $("#plKLbl").textContent = N(+k.value); $("#plSLbl").textContent = N(+s.value); };
  k.oninput = lbl; s.oninput = lbl; lbl();
  $("#plRun").textContent = T("run");
  $("#plRun").onclick = runPlan;
  if (!S.plan || S.plan.region !== S.plRegion || S.plan.service !== S.plSvc) return runPlan();
  drawPlan();
}
async function runPlan() {
  const btn = $("#plRun");
  btn.disabled = true; btn.innerHTML = `<span class="spin"></span>${T("running")}`;
  try {
    S.plan = await api(`/api/plan?region=${S.plRegion}&service=${S.plSvc}&k=${$("#plK").value}&scenarios=${$("#plS").value}&exact=${$("#plExact").checked}`);
  } finally { btn.disabled = false; btn.textContent = T("run"); }
  drawPlan();
}
async function drawPlan() {
  const p = S.plan, g = await grid(p.service);
  const newly = new Map();
  (p.sites || []).forEach((s) => (s.cells || []).forEach((c) => newly.set(c, s.rank)));
  const facs = S.facilities.filter((f) => f.category === p.service && f.region === p.region).map((f) => ({ ...f, kind: f.category }));
  const T0 = p.standard_min;
  drawMap($("#plMap"), {
    vb: regionVB(p.region), g, highlight: p.region, facilities: facs, sites: p.sites || [],
    colorAt: (i) => { if (newly.has(g.id[i])) return "#f6b48f"; return g.region[i] === p.region ? (g.minutes[i] > T0 ? RAMP[binOf(g.minutes[i])] : "#e4e9ef") : null; },
    legendExtra: `<div class="dotleg"><span><i style="background:#17201b;border-radius:3px"></i>${T("legend_fac")[p.service]}</span><span><i style="background:${C_NOMINAL}"></i>${T("legend_fac").site}</span><span><i style="background:#f6b48f;border-radius:2px"></i>${AR() ? "تُغطّى بالخطة" : "Newly covered"}</span></div>`,
    tip: (i) => `<b>${N(g.minutes[i], 0)} ${T("min")}</b> ${T("to_k")(T("svc")[p.service])}<br>${N(g.population[i])} ${T("people")}${newly.has(g.id[i]) ? `<br>${AR() ? "يغطيها الموقع" : "Covered by site"} ${N(newly.get(g.id[i]))}` : ""}`,
  });
  if (!p.sites || !p.sites.length) {
    $("#plKpis").innerHTML = `<div style="grid-column:1/-1" class="empty">${T("no_gap")}</div>`;
    $("#sitesTbl").innerHTML = ""; $("#robChart").innerHTML = ""; $("#robLegend").innerHTML = ""; $("#robNote").textContent = "";
    return;
  }
  const added = p.sites.reduce((a, s) => a + s.added_population, 0);
  const gap = p.greedy_gap !== undefined ? P(p.greedy_gap, 1) : T("res_na");
  $("#plKpis").innerHTML = [[N(added), T("res")[0]], [P(p.share_of_uncovered_closed, 1), T("res")[1]], [gap, T("res")[2] + (p.exact_status ? ` · ${T("secs")(N(p.seconds, 1))}` : "")]]
    .map(([v, l]) => `<div><div class="v tnum">${v}</div><div class="l">${l}</div></div>`).join("");
  const r = p.robust;
  groupedBars($("#robChart"), {
    cats: T("rob_cat"),
    series: [{ name: T("nominal"), color: C_NOMINAL, values: [r.expected_visits_nominal_plan, r.p05_visits_nominal_plan] },
             { name: T("robust"), color: C_ROBUST, values: [r.expected_visits_robust_plan, r.p05_visits_robust_plan] }],
    yFmt: (v, full) => (full ? N(v) : v >= 1e6 ? N(v / 1e6, 1) + (AR() ? " م" : "M") : v >= 1e3 ? N(v / 1e3) + (AR() ? " ألف" : "k") : N(v)),
  });
  legend($("#robLegend"), [{ name: T("nominal"), color: C_NOMINAL }, { name: T("robust"), color: C_ROBUST }]);
  $("#robNote").textContent = T("rob_note")(N(r.expected_visits_robust_plan - r.expected_visits_nominal_plan), N(r.p05_visits_robust_plan - r.p05_visits_nominal_plan), P(Math.max(0, r.mean_regret_robust), 1));
  const th = T("th");
  $("#sitesTbl").innerHTML = `<thead><tr>${th.map((h, i) => `<th class="${i ? "n" : ""}">${h}</th>`).join("")}</tr></thead><tbody>` +
    p.sites.map((s) => {
      const f = s.selection_frequency, cls = f >= 0.6 ? "hi" : f >= 0.3 ? "mid" : "lo";
      return `<tr><td class="pin-n">${N(s.rank)}</td><td class="n"><bdi>${esc(s.governorate)}</bdi></td><td class="n">${N(s.added_population)}</td><td class="n">${N(s.added_visits)}</td><td class="n"><span class="stab ${cls}">${P(f)}</span></td><td class="n ${s.in_nominal_plan ? "yes" : "no"}">${s.in_nominal_plan ? T("yes") : T("no")}</td></tr>`;
    }).join("") + "</tbody>";
}

/* ================================================================ quality */
async function renderQuality() {
  if (!S.quality) S.quality = await api("/api/quality");
  const q = S.quality, cl = q.classification;
  const vals = [N(cl.raw_amenity_hospital), N(cl.category_counts.hospital), N(q.national.hospitals_gastat_2023), P(cl.reclassified_share)];
  $("#qKpis").innerHTML = vals.map((v, i) => `<div class="card"><div class="v tnum">${v}</div><div class="l">${T("q_kpi")[i]}</div><div class="s">${T("q_kpi_sub")[i]}</div></div>`).join("");
  const h = cl.holdout, methods = ["raw_osm_tags", "keyword_rules", "weakly_supervised_classifier", "hybrid_rules_then_classifier"];
  $("#clsTbl").innerHTML = `<thead><tr>${T("cls_cols").map((c, i) => `<th class="${i ? "n" : ""} ${i && false ? "" : ""}">${c}</th>`).join("")}</tr></thead><tbody>` +
    methods.map((m) => { const r = h[m], hl = m === "hybrid_rules_then_classifier" ? "col-hl" : ""; return `<tr><td class="${hl}">${T("methods")[m]}</td>${["accuracy", "macro_f1", "hospital_f1", "phc_f1"].map((k) => `<td class="n ${hl}">${N(r[k], 2)}</td>`).join("")}</tr>`; }).join("") + "</tbody>";
  const comp = q.completeness.filter((r) => r.hospitals_gastat_2023);
  groupedBars($("#compChart"), {
    cats: comp.map((r) => nm(regionMeta(r.region))),
    series: [{ name: T("osm"), color: C_ROBUST, values: comp.map((r) => r.hospitals_osm) }, { name: T("official"), color: C_OFFICIAL, values: comp.map((r) => r.hospitals_gastat_2023) }],
    yFmt: (v) => N(v), H: 300,
  });
  legend($("#compLegend"), [{ name: T("osm"), color: C_ROBUST }, { name: T("official"), color: C_OFFICIAL }]);
  $("#exList").innerHTML = q.examples.map((e) => `<li><span><b>${esc(e.name)}</b>${e.name_en && e.name_en !== e.name ? ` <span class="sub">· ${esc(e.name_en)}</span>` : ""}</span>
    <span class="tag">amenity=${esc(e.amenity)}</span><span><span class="arrow">${AR() ? "←" : "→"}</span> <b>${T("cat")[e.category]}</b></span></li>`).join("");
}

/* ================================================================ governance */
function renderGov() {
  $("#archList").innerHTML = T("arch_items").map((x) => `<li>${esc(x)}</li>`).join("");
  $("#pdplList").innerHTML = T("pdpl_items").map((x) => `<li>${esc(x)}</li>`).join("");
  $("#limitsList").innerHTML = T("limits_items").map((x) => `<li>${esc(x)}</li>`).join("");
  $("#srcTbl").innerHTML = `<thead><tr>${T("src_cols").map((c) => `<th>${c}</th>`).join("")}</tr></thead><tbody>` +
    SOURCES.map(([a, b, c]) => `<tr><td><bdi>${esc(a)}</bdi></td><td>${esc(b[S.lang])}</td><td><bdi>${esc(c)}</bdi></td></tr>`).join("") + "</tbody>";
}

/* ================================================================ init */
async function init() {
  const [geo, summary, fac] = await Promise.all([api("/static/geo.json"), api("/api/summary"), api("/api/facilities")]);
  S.geo = geo; S.summary = summary; S.facilities = fac.items;
  buildPaths();
  $("#langBtn").addEventListener("click", () => { S.lang = AR() ? "en" : "ar"; renderShell(); renderPage(); });
  $("#allocN").addEventListener("input", (e) => { S.allocN = +e.target.value; $("#allocNLbl").textContent = N(S.allocN); clearTimeout(S._at); S._at = setTimeout(renderAllocation, 120); });
  window.addEventListener("hashchange", () => { const p = location.hash.slice(1); if (p && p !== S.page && PAGES.some(([k]) => k === p)) go(p); });
  let rs; window.addEventListener("resize", () => { clearTimeout(rs); rs = setTimeout(renderPage, 200); });
  const h = location.hash.slice(1);
  S.page = PAGES.some(([k]) => k === h) ? h : "overview";
  renderShell(); renderPage();
}
init();
