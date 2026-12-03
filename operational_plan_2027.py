# -*- coding: utf-8 -*-
"""IPC 2027 proposed operational plan. Plan values transcribed from the department-provided 2027 source; external approval is separate."""
import streamlit as st
import json, csv, io, math, datetime, calendar, zipfile

IPC_RELEASE = "2026.12.03-r28"
PLAN_SOURCE = "IPC_Operational Plan 2027.pptx"
PLAN_VERSION = "IPC-2027-source-2026-11-30"
from html import escape

KPIS = [
(52,"2.4.4","HQI(3.2.2)","Percentage of Hand Hygiene Compliance","نظافة اليدين","OO-01","up","%", "ratio",100,"فرص الالتزام / الفرص المرصودة"),
(58,"2.4.10","QFR-32","CAUTI Rate","عدوى القسطرة البولية","OO-02","down","لكل 1000 يوم قسطرة","ratio",1000,"حالات CAUTI / أيام القسطرة البولية"),
(59,"2.4.11","QFR-33 / SOF-19","CLABSI Rate (Adult)","عدوى الخط المركزي للبالغين","OO-03","down","لكل 1000 يوم خط مركزي","ratio",1000,"حالات البالغين / أيام الخط المركزي للبالغين"),
(60,"2.4.12","QFR-34","CLABSI Rate (NICU)","عدوى الخط المركزي لحديثي الولادة","OO-04","down","لكل 1000 يوم خط مركزي","ratio",1000,"حالات NICU / أيام الخط المركزي NICU؛ تحقق من فئات الوزن"),
(61,"2.4.13","QFR-35","Possible Ventilator-Associated Pneumonia (PVAP)","PVAP","OO-05","down","تحدد من البطاقة","direct",1,"استخدم نتيجة PVAP المعتمدة؛ لا تستبدلها بـVAE أو VAP"),
(62,"2.4.14","QFR-36","Hospital Acquired Infection Outbreak","تفشي العدوى المكتسبة","OO-06","down","تحدد من البطاقة","direct",1,"تعريف ووحدة المؤشر وفق QFR-36؛ لا تفترض أنه عدد"),
(63,"2.4.15","HQI(3.3.1)","CLABSI Rate","CLABSI – HQI","OO-07","down","تحدد من البطاقة","direct",1,"بطاقة HQI مستقلة؛ لا تجمع أو تنسخ 59 و60 تلقائياً")
]
# Source slides 1–4. Numeric plan table and narrative goals are intentionally separate.
# b, n, annual, Q1–Q4, printed calculation cell, exact objective threshold.
PLAN_VALUES={
52:(81,75,83.85,[81.7,82.4,83.1,83.85],"2.85%",83.85),
58:(0.30,0.54,0.25,[0.28,0.27,0.26,0.25],"0. 5",0.255),
59:(0.64,0.95,0.54,[0.61,0.59,0.57,0.54],"0.10",0.544),
60:(0.85,1.30,0.72,[0.81,0.78,0.75,0.72],"0.13",0.7225),
61:(1.10,1.80,0.93,[1.05,1.01,0.97,0.93],"0.16",0.935),
62:(0,0,0,[0,0,0,0],"0",0),
63:(0.70,1.10,0.60,[0.67,0.64,0.62,0.60],"0.10",0.595),
}
# Waqaya 2025 benchmark values supplied by the department; original report pending verification.
WAQAYA_2025_SOURCE="2025 Waqaya Annual Report | القيم المرسلة من القسم"
WAQAYA_2025=[
("A-CLABSI","Adult M/S ICU","CLABSI",0.95,"1000 يوم خط مركزي",1000,59),
("A-CAUTI","Adult M/S ICU","CAUTI",0.54,"1000 يوم قسطرة بولية",1000,58),
("A-VAE","Adult M/S ICU","VAE",2.57,"1000 يوم تنفس صناعي",1000,None),
("N-CLABSI","NICU","CLABSI",1.30,"1000 يوم خط مركزي",1000,60),
("N-PEDVAE","NICU","Ped VAE",1.62,"1000 يوم تنفس صناعي",1000,None),
("P-CLABSI","PICU","CLABSI",1.16,"1000 يوم خط مركزي",1000,None),
("P-CAUTI","PICU","CAUTI",0.76,"1000 يوم قسطرة بولية",1000,None),
("P-PEDVAE","PICU","Ped VAE",1.32,"1000 يوم تنفس صناعي",1000,None),
("SSI-CSEC","SSI","CSEC",0.59,"100 عملية من النوع المحدد",100,None),
("SSI-APPY","SSI","APPY",0.45,"100 عملية من النوع المحدد",100,None),
("SSI-CHOL","SSI","CHOL",0.07,"100 عملية من النوع المحدد",100,None),
("SSI-ORIF","SSI","ORIF",0.62,"100 عملية من النوع المحدد",100,None),
("SSI-CABG","SSI","CABG",1.49,"100 عملية من النوع المحدد",100,None),
("SSI-CARD","SSI","CARD",1.72,"100 عملية من النوع المحدد",100,None),
("DE","Dialysis Events","DE Rate",1.52,"100 شهر-مريض",100,None),
]
def waqaya_catalog():
    return [{"المجال":g,"المؤشر":name,"مرجع 2025":v,"لكل":u,"مؤشر الخطة المطابق رقمياً":k,"المصدر":WAQAYA_2025_SOURCE,"حالة المصدر":"بانتظار مطابقة التقرير الأصلي"} for _,g,name,v,u,factor,k in WAQAYA_2025]
PLAN_OWNER="مكافحة العدوى / د. الوليد الرقيبة"
STRATEGIC=[
("SO-01",52,"إطار HQI","نسبة الالتزام بنظافة اليدين"),
("SO-02",58,"إطار QFR","معدل عدوى المسالك البولية المرتبطة بالقسطرة"),
("SO-03",59,"إطارا QFR وSOF","معدل عدوى مجرى الدم المرتبطة بالقسطرة المركزية للبالغين"),
("SO-04",60,"إطار QFR","معدل عدوى مجرى الدم المرتبطة بالقسطرة المركزية في العناية المركزة لحديثي الولادة"),
("SO-05",61,"إطار QFR","الالتهاب الرئوي المحتمل المرتبط بجهاز التنفس الصناعي"),
("SO-06",62,"إطار QFR","تفشي العدوى المكتسبة في المستشفى"),
("SO-07",63,"إطار HQI","معدل عدوى مجرى الدم المرتبطة بالقسطرة المركزية"),
]
GOALS=[
("OO-01","52","رفع الالتزام بنظافة اليدين في المنشآت المشمولة بالمؤشر خلال عام 2027.",PLAN_OWNER,"HQI(3.2.2)","رفع نسبة الالتزام من 81% إلى 83.85% على الأقل بنهاية 2027."),
("OO-02","58","خفض معدل عدوى المسالك البولية المرتبطة بالقسطرة خلال عام 2027.",PLAN_OWNER,"QFR-32","خفض معدل CAUTI من 0.30 إلى 0.255 أو أقل بنهاية 2027."),
("OO-03","59","خفض معدل عدوى مجرى الدم المرتبطة بالقسطرة المركزية للبالغين خلال عام 2027.",PLAN_OWNER,"QFR-33 / SOF-19","خفض معدل CLABSI للبالغين من 0.64 إلى 0.544 أو أقل بنهاية 2027."),
("OO-04","60","خفض معدل عدوى مجرى الدم المرتبطة بالقسطرة المركزية في العناية المركزة لحديثي الولادة خلال عام 2027.",PLAN_OWNER,"QFR-34","خفض معدل CLABSI لحديثي الولادة من 0.85 إلى 0.7225 أو أقل بنهاية 2027."),
("OO-05","61","خفض مؤشر الالتهاب الرئوي المحتمل المرتبط بجهاز التنفس الصناعي خلال عام 2027.",PLAN_OWNER,"QFR-35","خفض مؤشر PVAP من 1.10 إلى 0.935 أو أقل بنهاية 2027."),
("OO-06","62","المحافظة على عدم حدوث تفشيات للعدوى المكتسبة في المستشفيات، مع استمرار الترصد والإبلاغ خلال عام 2027.",PLAN_OWNER,"QFR-36","المحافظة على قيمة مؤشر تفشي العدوى عند صفر طوال عام 2027."),
("OO-07","63","خفض معدل عدوى مجرى الدم المرتبطة بالقسطرة المركزية ضمن نطاق مؤشر HQI خلال عام 2027.",PLAN_OWNER,"HQI(3.3.1)","خفض معدل CLABSI الخاص بالمؤشر 63 من 0.70 إلى 0.595 أو أقل بنهاية 2027."),
]
SUPPORT_GOALS=[
("OO-08","داخلي","جودة البيانات والحوكمة","إدارة الأداء والترصد","وقاية 2026","مسار مساند، ليس هدفاً إضافياً في الملف الرئيسي"),
("OO-09","داخلي","معايير مكافحة العدوى والتدريب","التدقيق والتدريب","IPC KSA","مسار مساند، ليس هدفاً إضافياً في الملف الرئيسي"),
]
# id, goal, name, owner, type, Q1-Q4 outputs, local process metric, proposed target, resources
PROJECTS=[
("IN-01","OO-01","رصد الالتزام بنظافة اليدين والتغذية الراجعة","نظافة الأيدي والتدريب","مبادرة",["توحيد خطة الرصد وتدريب المراقبين","تغذية راجعة للأقسام منخفضة الأداء","تدقيق جودة الرصد وتدخلات موجهة","تقييم الأثر وخطة الاستدامة"],"نسبة الوحدات المستهدفة ذات تغذية راجعة شهرية","100%","مراقبون مدربون؛ مطهرات؛ أدوات الرصد"),
("IN-02","OO-01","توافر مطهرات اليدين عند نقاط الرعاية","نظافة الأيدي + الإمداد","مشروع",["حصر توافر المطهر عند نقطة الرعاية","معالجة النواقص حسب الأولوية","تدقيق التوافر والاستهلاك","مراجعة الاستدامة"],"نسبة نقاط الرعاية المستهدفة المستوفية","≥95%","مطهرات وحوامل؛ جولات؛ توريد"),
("IN-03","OO-02","الوقاية من عدوى القسطرة البولية (CAUTI)","الترصد + التمريض","مبادرة",["حصر الاستخدام وتدريب الإدخال والصيانة","مراجعة ضرورة القسطرة يومياً","تحليل الحالات وتدقيق الحزمة","مراجعة المعدل والاستخدام"],"الالتزام بحزمة القسطرة وفق أداة معتمدة","≥95%","حزم إدخال؛ قوائم تدقيق؛ تمريض"),
("IN-04","OO-03","الوقاية من عدوى الخط المركزي للبالغين","الترصد + العناية المركزة","مبادرة",["تقييم فجوات حزم الخط المركزي","تطبيق تدقيق الإدخال والصيانة","مراجعة الحالات مع الفريق متعدد التخصصات","تقييم النتائج والتحقق"],"الالتزام بحزمة الخط المركزي","≥95%","عربة إدخال؛ أدوات معقمة؛ تدريب"),
("IN-05","OO-04","الوقاية من عدوى الخط المركزي لحديثي الولادة","الترصد + NICU","مبادرة",["تدقيق المقامات حسب فئات الوزن","تدريب وتقييم كفاءة الفريق","مراجعة الحالات والحزم حسب الفئة","تقييم مستقل لمؤشر NICU"],"اكتمال تحقق مقامات NICU","100%","كوادر NICU؛ أدوات تدقيق؛ وقت تدريب"),
("IN-06","OO-05","الوقاية من PVAP","الترصد + العلاج التنفسي","مبادرة",["تأكيد بطاقة PVAP وتعريف الفئة","تطبيق حزمة جهاز التنفس المعتمدة","مراجعة الأحداث والتزام الحزمة","تقييم الأثر والتحقق من البيانات"],"الالتزام بالحزمة حسب الفئة المؤهلة","≥95%","علاج تنفسي؛ أدوات رصد؛ تدريب"),
("IN-07","OO-06","الكشف المبكر عن التفشيات والاستجابة لها","فريق الاستجابة السريعة","مشروع",["تحديث خطة التفشي وقائمة الاتصال","تمرين محاكاة وتقييم الفجوات","مراجعة زمن الإبلاغ والإغلاق","تقييم الجاهزية والدروس المستفادة"],"نسبة التفشيات المستوفية للإبلاغ حسب الدليل","100%","مختبر؛ فريق RRT؛ أدوات عزل؛ محاكاة"),
("IN-08","OO-07","مصالحة بيانات HQI","الترصد + الجودة","نشاط تشغيلي",["تأكيد بطاقة HQI والنطاق والمصدر","مطابقة البسط والمقام مع المصدر","تدقيق مستقل لعينة السجلات","اعتماد نتيجة السنة وفق البطاقة"],"نسبة دورات التحقق المكتملة","100%","محلل بيانات؛ إدارة الجودة؛ سجلات مجمعة"),
("IN-09","OO-08","موثوقية الترصد والتحقق","وحدة الترصد","مشروع",["حصر المنشآت والنطاقات وتعريف المقامات","تنفيذ تحقق دوري من بيانات الترصد","معالجة الفجوات وإعادة التحقق","إقفال قاعدة البيانات وتقييم الجودة"],"اكتمال تقارير الترصد المستحقة","100%","محلل؛ أدوات التحقق؛ وصول للمصادر المعتمدة"),
("IN-10","OO-08","إدارة الأداء والتقارير التشغيلية","رئيس القسم + إدارة الأداء","نشاط تشغيلي",["اعتماد خط الأساس والمستهدفات وخطة الرفع","مراجعة فجوات شهرية مع الملاك","مراجعة المخاطر والخطط التصحيحية","التقرير السنوي وخطة 2028"],"تقارير الأداء الشهرية في موعدها","12/12","وقت اجتماعات؛ لوحة متابعة؛ دعم تقني"),
("IN-11","OO-09","جولات مبنية على المخاطر | ICA","وحدة التدقيق والجولات","نشاط تشغيلي",["تصنيف المنشآت وخطة الزيارات","جولات مستهدفة وخطط إغلاق","إعادة تدقيق الفجوات عالية الخطورة","تقييم إغلاق الإجراءات"],"نسبة الإجراءات عالية الخطورة المغلقة بموعدها","≥90%","مدققون؛ أدوات ICA؛ تنقلات"),
("IN-12","OO-09","التدريب على مهارات مكافحة العدوى الأساسية (BICSL)","وحدة التدريب","مبادرة",["حصر الاحتياج والفئات المستهدفة","دورات وتقييم كفاءة عملي","استكمال المتأخرين وإعادة التقييم","تقييم التغطية والأثر"],"نسبة المستهدفين المستكملين للتدريب","≥95%","مدربون؛ قاعات؛ أدوات محاكاة"),
("IN-13","OO-09","التعقيم المركزي وإعادة معالجة الأجهزة الطبية","التعقيم المركزي وفريق مكافحة العدوى","مبادرة",["تقييم الالتزام بمعايير التعقيم وإعادة المعالجة","معالجة الأولويات وتدريب الفرق","تدقيق مراحل التنظيف والتطهير والتعقيم للأجهزة الطبية حسب تصنيفها","إعادة تقييم ومراجعة المخزون"],"نسبة الإجراءات الحرجة المغلقة","≥90%","مستلزمات؛ صيانة؛ أدوات التدقيق"),
("IN-14","OO-09","الوقاية من التعرضات المهنية والعدوى لدى العاملين","عيادة صحة العاملين","مبادرة",["حصر الفئات حسب التعرض وخطة التطعيم","متابعة التطعيم والتدريب على الإبلاغ","مراجعة التعرضات والتدابير الوقائية","تقييم تغطية الفئات المستهدفة"],"نسبة الفئات المستهدفة ذات تقييم موثق","≥95%","لقاحات وفق السياسة؛ PPE؛ عيادة العاملين"),
]
RISKS=[
("R-01","IN-09","اختلاف التعاريف أو المقامات بين المنشآت",4,5,"توحيد بطاقات القياس والتحقق من النطاق والمقامات","وحدة الترصد"),
("R-02","IN-10","عدم اكتمال بيانات 2026 أو تأخر البطاقات",4,4,"توثيق إقفال الأساس الوارد في الملف وطلب البطاقات والقيم المرجعية ومراجعة الفروق","إدارة الأداء"),
("R-03","IN-03","نقص المستلزمات أو تأخر الإمداد",3,5,"حصر الاحتياج ومخزون الأمان والتصعيد للإمداد","الإمداد + التمريض"),
("R-04","IN-07","تأخر الإبلاغ عن التفشي",3,5,"اختبار قنوات الإبلاغ والتصعيد ومحاكاة الاستجابة","فريق RRT"),
("R-05","IN-01","تحيز الملاحظة أو تفاوت المراقبين",4,3,"تدريب المراقبين ومراجعة توزيع الفرص والتحقق","نظافة الأيدي"),
("R-06","IN-05","خلط فئات NICU أو نطاق HQI",3,5,"تحقق منفصل ومصالحة البطاقات قبل النشر","الترصد + الجودة"),
("R-07","IN-12","ضعف التغطية التدريبية وتغير الكوادر",3,4,"خطة بدلاء وجدولة تدريب مرنة وإعادة تقييم الكفاءة","التدريب"),
("R-08","IN-10","فقد البيانات عند إعادة نشر التطبيق",3,5,"نسخ احتياطي مؤسسي وتخزين دائم قبل الاعتماد","تقنية المعلومات"),
]
def parse_num(s):
    if str(s).strip()=="":
        return None
    v=float(str(s).strip())
    if not math.isfinite(v) or v<0:
        raise ValueError("أدخل قيمة رقمية غير سالبة ومحدودة")
    return v

KPI_GUIDANCE={
52:("فرص الالتزام ÷ الفرص المرصودة × 100؛ تحقق من نطاق الرصد والفئات.","نموذج الرفع 2027 ش8؛ IPC KSA دليل نظافة اليدين.","لا تفترض أن 100% هي القيمة المرجعية الرسمية؛ مثال المنهجية ليس بطاقة المؤشر."),
58:("حالات CAUTI ÷ أيام القسطرة البولية × 1000.","وقاية v3.0، ص54 و221؛ QFR-32.","لا تستخدم معدل استخدام القسطرة بدلاً من معدل العدوى."),
59:("حالات CLABSI للبالغين ÷ أيام الخط المركزي للبالغين × 1000.","وقاية v3.0، ص36 و221؛ QFR-33/SOF-19.","مرجع تاريخي GDIPC 2025 للعناية المركزة للبالغين: 0–0.9 = 100% من درجة التقييم؛ >0.9–1.8 = 50%؛ >1.8 = 0%. ليست مستهدفات HHC 2027."),
60:("حالات CLABSI في NICU ÷ أيام الخط المركزي NICU × 1000؛ تحقق من فئات الوزن والنطاق.","وقاية v3.0، ص36 و221؛ QFR-34.","GDIPC 2025 تاريخياً: 0–1.12 = 100% من درجة التقييم؛ >1.12–2.22 = 50%؛ >2.22 = 0%. ليست مستهدفات HHC 2027."),
61:("PVAP حالة محددة ضمن VAE؛ بطاقة QFR-35 تحدد الفئة والبسط والمقام.","وقاية v3.0، فصل Adult VAE ص63؛ نموذج الرفع ش9.","لا تستبدل PVAP بمعدل VAE الكلي أو VAP."),
62:("تعريف Hospital Acquired Infection Outbreak واتجاهه ووحدته تحتاج بطاقة QFR-36.","نموذج الرفع ش9؛ GDIPC 2025 ص7320 من ملف IPC KSA المجمع.","بطاقة 2025 تقيس سرعة الكشف والاحتواء بنسبة؛ لا تفترض أن QFR-36 عدد تفشيات أو نفس النسبة. لا تحفز إخفاء البلاغات."),
63:("CLABSI Rate ضمن HQI(3.3.1) له نطاق مستقل عن 59 و60.","نموذج الرفع ش9؛ وقاية v3.0 ص221 للمعدل العام.","لا تنسخ أو تجمع نتائج 59 و60 دون تعريف HQI.")
}
def target(b,n,r,d):
    if None in (b,n,r) or d not in ("up","down"): return None,None
    calc=b+.15*(r-b)
    return calc, (max(calc,n) if d=="up" else min(calc,n))

def achieved(b,t,a,d):
    if None in (b,t,a) or d not in ("up","down"): return None
    sign=1 if d=="up" else -1
    needed=sign*(t-b)
    if needed<0: return None
    if needed==0: return 100.0 if sign*(a-t)>=0 else 0.0
    return max(0,min(100,100*sign*(a-b)/needed))

def qtargets(cfg,d):
    if "plan_q" in cfg:return list(cfg["plan_q"])
    b,n,r=(cfg.get(k) for k in ("b","n","r"))
    _,t=target(b,n,r,d)
    if t is None:return [None]*4
    # Annual counts require approved period-specific targets, not annual thresholds repeated per quarter.
    if cfg.get("mode")=="count":return [None]*4
    clamp=max if d=="up" else min
    if cfg.get("fallback"):
        return [None]+[clamp(b+(t-b)*i/3,n) for i in range(1,4)]
    return [clamp(b+(t-b)*i/4,n) for i in range(1,5)]

def fmt(v):
    return "—" if v is None else f"{v:,.4f}".rstrip("0").rstrip(".") if v%1 else f"{v:,.0f}"

def csv_bytes(rows):
    # Neutralize spreadsheet formula injection in user-entered text.
    s=io.StringIO()
    if not rows:return b""
    w=csv.DictWriter(s,fieldnames=list(rows[0]))
    w.writeheader()
    for row in rows:
        w.writerow({k:("'"+v if isinstance(v,str) and v[:1] in ("=","+","-","@","\t","\r") else v) for k,v in row.items()})
    return s.getvalue().encode("utf-8-sig")

# Native Vega-Lite charts: no external chart service or additional dependency.
CHART_COLORS=["#137c80","#3976a3","#d69b38","#b84646","#8595a5","#6b62a4"]
STATE_COLORS={"ملتزم":"#16866a","غير ملتزم":"#b84646","لا نتيجة قابلة للتقييم":"#9aa9b6","محقق":"#16866a","غير محقق":"#b84646","لا نتيجة":"#9aa9b6","مكتمل":"#16866a","جارٍ":"#3976a3","متعثر":"#d69b38","متأخر":"#b84646","لم يبدأ":"#b8c4ce","مستوفى":"#16866a","يحتاج استكمال":"#d69b38","غير مستحق":"#dce5ed","لم ترد نتيجة":"#d69b38","متوفر":"#16866a"}
def ipc_chart(rows, spec):
    if not rows:return
    spec={"data":{"values":rows},"height":260,"background":"transparent","config":{"view":{"stroke":None},"axis":{"labelFontSize":12,"titleFontSize":12,"labelLimit":220,"gridColor":"#e5ebf0","labelColor":"#465e70","titleColor":"#465e70","domainColor":"#dce5eb","tickColor":"#dce5eb"},"legend":{"orient":"bottom","labelLimit":240,"labelFontSize":12,"labelColor":"#465e70"}} ,**spec}
    try:st.vega_lite_chart(spec=spec,use_container_width=True,theme=None)
    except Exception:
        st.caption("تعذر عرض الرسم؛ القيم متاحة أدناه.")
        st.dataframe([{k:v for k,v in row.items() if k not in ("segment","order")} for row in rows],hide_index=True,use_container_width=True)
def ipc_bars(rows,title,unit="العدد",order=None):
    if title:st.markdown("##### "+title)
    vals=[r for r in rows if r.get("value") is not None]
    if not vals:st.markdown('<div class="ipc-viz-empty">بانتظار البيانات</div>',unsafe_allow_html=True);return
    labels=list(dict.fromkeys(r["label"] for r in vals))
    labels=[l for l in order if l in labels]+[l for l in labels if l not in order] if order else sorted(labels,key=lambda l:max(r["value"] for r in vals if r["label"]==l),reverse=True)
    series=list(dict.fromkeys(r.get("series","") for r in vals))
    colors={v:CHART_COLORS[i%len(CHART_COLORS)] for i,v in enumerate(series)}
    maximum=max([r["value"] for r in vals]+[0])
    limit=max(maximum,100) if unit=="%" else maximum or 1
    html='<div class="ipc-viz"><div class="ipc-viz-unit">'+escape(unit)+'</div>'
    for label in labels:
        html+='<div class="ipc-bar-group"><div class="ipc-bar-label">'+escape(str(label))+'</div>'
        for r in vals:
            if r["label"]!=label:continue
            v=r["value"];ser=r.get("series","");color=colors[ser]
            html+='<div class="ipc-bar-row">'+('<span class="ipc-bar-series">'+escape(str(ser))+'</span>' if ser else '')+'<div class="ipc-bar-track"><i style="background:'+color+';width:'+str(max(0,min(100,100*v/limit)))+'%"></i></div><b>'+escape(fmt(v))+('</b>' if unit!="%" else '%</b>')+'</div>'
        html+='</div>'
    st.markdown(html+'</div>',unsafe_allow_html=True)
def ipc_trend(rows,title,unit="قيمة المؤشر",periods=None):
    if title:st.markdown("##### "+title)
    periods=periods or ["2026","Q1","Q2","Q3","Q4"]
    groups={}
    for r in rows:groups.setdefault(r["series"],{})[r["period"]]=r.get("value")
    vals=[v for data in groups.values() for p,v in data.items() if p in periods and v is not None]
    if not vals:st.markdown('<div class="ipc-viz-empty">لا توجد نتائج مسجلة</div>',unsafe_allow_html=True);return
    palette={"المستهدف":"#137c80","النتيجة":"#3976a3","الوطني":"#d69b38","حد الهدف النصي":"#8c70b3"}
    colors={name:palette.get(name,CHART_COLORS[i%len(CHART_COLORS)]) for i,name in enumerate(groups)}
    lo=min(vals);hi=max(vals);span=hi-lo or max(abs(hi)*.15,.1)
    ymin=max(0,lo-span*.16);ymax=hi+span*.20
    if ymax<=ymin:ymax=ymin+1
    W=760 if len(periods)>6 else 640;H=270;L=66;R=40;T=30;B=42
    def xx(i):return L+(W-L-R)*i/max(1,len(periods)-1)
    def yy(v):return T+(H-T-B)*(ymax-v)/(ymax-ymin)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="مسار المؤشر" style="display:block;overflow:visible;font-family:Arial,sans-serif">'
    for i in range(5):
        v=ymin+(ymax-ymin)*i/4;y=yy(v)
        svg+=f'<line x1="{L}" x2="{W-R}" y1="{y}" y2="{y}" stroke="#e6edf2"/><text x="{L-9}" y="{y+4}" fill="#65798a" font-size="14" text-anchor="end">{escape(fmt(round(v,3)))}</text>'
    for i,p in enumerate(periods):
        svg+=f'<text x="{xx(i)}" y="{H-13}" text-anchor="middle" font-size="14" fill="#536b78">{escape(str(p))}</text>'
    for name,data in groups.items():
        color=colors[name];segments=[];segment=[]
        for i,p in enumerate(periods):
            v=data.get(p)
            if v is None:
                if segment:segments.append(segment);segment=[]
            else:segment.append((i,p,v))
        if segment:segments.append(segment)
        for seg in segments:
            pts=" ".join(f"{xx(i):.2f},{yy(v):.2f}" for i,p,v in seg)
            dash=' stroke-dasharray="7 5"' if name=="الوطني" else ""
            if name=="المستهدف" and len(seg)>1:
                area=pts+f" {xx(seg[-1][0]):.2f},{H-B} {xx(seg[0][0]):.2f},{H-B}"
                svg+=f'<polygon points="{area}" fill="{color}" opacity=".055"/>'
            svg+=f'<polyline points="{pts}" stroke="{color}" stroke-width="2.8" fill="none" stroke-linejoin="round"{dash}/>'
            for i,p,v in seg:
                label=fmt(v)+("%" if unit=="%" else "")
                svg+=f'<circle cx="{xx(i)}" cy="{yy(v)}" r="4.5" fill="{color}" stroke="white" stroke-width="1.5"><title>{escape(name+" · "+str(p)+" · "+label)}</title></circle>'
                if name in ("المستهدف","المستهدف الافتراضي") and len(periods)<=5:
                    svg+=f'<text x="{xx(i)}" y="{yy(v)-12}" font-size="14" font-weight="700" fill="{color}" text-anchor="middle">{escape(label)}</text>'
    svg+='</svg>'
    legend='<div class="ipc-viz-legend">'+''.join(f'<span><i style="background:{colors[name]}"></i>{escape(name)}</span>' for name,data in groups.items() if any(v is not None for v in data.values()))+'</div>'
    st.markdown('<div class="ipc-viz"><div class="ipc-viz-unit">'+escape(unit)+'</div><div class="ipc-trend-scroll">'+svg+'</div>'+legend+'</div>',unsafe_allow_html=True)
def ipc_matrix(rows,title,x_order,y_order=None):
    if title:st.markdown("##### "+title)
    if not rows:st.markdown('<div class="ipc-viz-empty">لا توجد بيانات</div>',unsafe_allow_html=True);return
    labels=y_order or list(dict.fromkeys(r["label"] for r in rows))
    lookup={(r["label"],r["period"]):r["state"] for r in rows}
    states=list(dict.fromkeys(r["state"] for r in rows))
    html='<div class="ipc-viz"><div class="ipc-matrix-scroll"><table class="ipc-matrix"><thead><tr><th>المؤشر / البند</th>'+''.join('<th>'+escape(str(p))+'</th>' for p in x_order)+'</tr></thead><tbody>'
    for label in labels:
        html+='<tr><th>'+escape(str(label))+'</th>'
        for period in x_order:
            state=lookup.get((label,period),"لا نتيجة")
            color=STATE_COLORS.get(state,"#8595a5")
            symbol={"محقق":"✓","مكتمل":"✓","متوفر":"✓","مستوفى":"✓","غير محقق":"!","متعثر":"!","متأخر":"!","لم ترد نتيجة":"!","يحتاج استكمال":"!","جارٍ":"◐"}.get(state,"—")
            html+='<td><span title="'+escape(state,quote=True)+'" style="background:'+color+'22;color:'+("#647586" if state in ("غير مستحق","لم يبدأ","لا نتيجة") else color)+';border:1px solid '+color+'44">'+symbol+'</span></td>'
        html+='</tr>'
    html+='</tbody></table></div><div class="ipc-viz-legend">'+''.join('<span><i style="background:'+STATE_COLORS.get(state,"#8595a5")+'"></i>'+escape(state)+'</span>' for state in states)+'</div></div>'
    st.markdown(html,unsafe_allow_html=True)
def ipc_flow(steps):
    html='<div style="display:flex;gap:8px;align-items:stretch;flex-wrap:wrap;direction:rtl;margin:12px 0 20px">'
    for i,(title,detail) in enumerate(steps):
        if i:html+='<div style="align-self:center;color:#6c8897;font-size:22px" aria-hidden="true">←</div>'
        html+='<div style="flex:1 1 130px;border:1px solid #dce6eb;background:#f0f6f7;border-radius:12px;padding:12px;min-width:120px"><div style="font-size:11px;color:#137c80">0'+str(i+1)+'</div><strong style="color:#153c4b">'+escape(title)+'</strong><div style="font-size:12px;color:#536b78;margin-top:6px">'+escape(detail)+'</div></div>'
    st.markdown(html+'</div>',unsafe_allow_html=True)
def ipc_donut(rows,title):
    if title:st.markdown("##### "+title)
    vals=[r for r in rows if r.get("value") is not None and r["value"]>0]
    total=sum(r["value"] for r in vals);parts=[];legend="";acc=0
    for i,r in enumerate(vals):
        color=STATE_COLORS.get(r["label"],CHART_COLORS[i%len(CHART_COLORS)])
        nxt=acc+100*r["value"]/total
        parts.append(f"{color} {acc:.5f}% {nxt:.5f}%");acc=nxt
        legend+='<div><span><i style="background:'+color+'"></i>'+escape(str(r["label"]))+'</span><b>'+escape(fmt(r["value"]))+'</b></div>'
    gradient="conic-gradient("+",".join(parts)+")" if parts else "#e6edf2"
    html='<div class="ipc-viz ipc-donut-card"><div class="ipc-gauge" style="background:'+gradient+'"><div><strong>'+escape(fmt(total))+'</strong><span>الإجمالي</span></div></div><div class="ipc-donut-legend">'+(legend or '<div>لا توجد حالات مسجلة</div>')+'</div></div>'
    st.markdown(html,unsafe_allow_html=True)
IPC_PAGES=["القيادة","التحليل التنفيذي","الأهداف والمبادرات","المستهدفات","الرصد والأداء","البرنامج الوقائي","المخاطر والتصحيح","الانحرافات والتكلفة","الموارد والاعتماد","التقارير والمراجع","المقارنات الوطنية"]
IPC_NAV_LABELS=dict(zip(IPC_PAGES,["01  القيادة التنفيذية","02  التحليل التنفيذي","03  الأهداف والمبادرات","04  المؤشرات والمستهدفات","05  الترصد والأداء","06  البرنامج الوقائي والتدريب","07  سجل المخاطر","08  الانحرافات والتكلفة","09  الموارد والاعتماد","10  التقارير التنفيذية","11  المقارنات الوطنية 2025"]))
IPC_STYLE="""<style>
.stApp {background:#f5f7fa !important;background-image:none !important}
[data-testid="stMainBlockContainer"], .block-container {max-width:1340px;padding-top:1.6rem;padding-bottom:2.5rem}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,[data-testid="stMain"] h4,[data-testid="stMain"] h5 {color:#18374a;letter-spacing:0;line-height:1.5}
[data-testid="stMain"] h2 {font-size:1.48rem;font-weight:800}
[data-testid="stMain"] h3 {font-size:1.18rem;font-weight:800}
[data-testid="stMain"] h5 {font-size:.98rem;font-weight:700}
[data-testid="stMetric"] {background:#fff;border:1px solid #e1e7ed;border-radius:14px;padding:14px 16px;min-height:104px;box-shadow:0 2px 8px #18374a06}
[data-testid="stMetricValue"] {color:#18374a;font-variant-numeric:tabular-nums;font-size:1.7rem}
[data-testid="stMetricLabel"] {color:#506476}
[data-testid="stForm"], [data-testid="stExpander"] {background:#fff;border:1px solid #e1e7ed;border-radius:13px}
[data-testid="stDataFrame"] {border:1px solid #e1e7ed;border-radius:12px;overflow:hidden}
[data-testid="stVegaLiteChart"] {background:white;border:1px solid #e1e7ed;border-radius:14px;padding:10px 8px;overflow:visible;direction:ltr;text-align:left;min-height:100px}
[data-testid="stVegaLiteChart"] canvas,[data-testid="stVegaLiteChart"] svg {max-width:100%}
[data-testid="stMain"] [data-testid="stTabs"] [role="tablist"] {gap:6px;border-bottom:1px solid #e1e7ed}
[data-testid="stMain"] [role="tab"] {font-weight:700;padding:10px 14px}
[data-testid="stMain"] [role="tab"][aria-selected="true"] {color:#137c80!important}
[data-testid="stMain"] input,[data-testid="stMain"] textarea {border-radius:8px}
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button,[data-testid="stMain"] [data-testid="stDownloadButton"] button {border-radius:9px;min-height:40px}
[data-testid="stMain"] [data-testid="stCaptionContainer"] {line-height:1.7}
.ipc-header {background:#092f40;border-radius:18px;padding:23px 26px;color:#fff;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:4px 0 15px}
.ipc-header h1 {font-size:1.85rem!important;color:white!important;margin:5px 0!important;line-height:1.4}
.ipc-header .ipc-kicker {color:#9ce4d9;font-size:11px;font-weight:700;letter-spacing:1.5px;direction:ltr;text-align:right}
.ipc-header .ipc-sub {color:#d0ebe7;font-size:13px}
.ipc-header .ipc-year {font-size:36px;line-height:1;font-weight:800;color:#9ce4d9;direction:ltr;font-variant-numeric:tabular-nums}
.ipc-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:8px 0 18px}
.ipc-card {background:#fff;border:1px solid #dfe7ee;border-radius:14px;padding:16px;min-width:0;box-shadow:0 2px 8px #18374a06}
.ipc-card .label {font-weight:700;color:#435a6a;font-size:13px;line-height:1.5}
.ipc-card .value {font-size:28px;color:#18374a;font-weight:800;line-height:1.3;margin:8px 0;direction:ltr;text-align:right;font-variant-numeric:tabular-nums}
.ipc-card .note {font-size:11px;color:#637586;line-height:1.5}
.ipc-card .track {background:#e8eef2;height:6px;border-radius:8px;margin-top:10px;overflow:hidden}
.ipc-card .track span {display:block;height:100%;background:#137c80;border-radius:8px}
.ipc-kpi-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:10px 0 18px}
.ipc-kpi {background:white;border:1px solid #dfe7ee;border-radius:14px;padding:15px;min-width:0}
.ipc-kpi .code {font-size:10px;color:#667d8d;direction:ltr;text-align:right}
.ipc-kpi .name {font-size:14px;font-weight:800;color:#18374a;margin:3px 0 10px}
.ipc-kpi .numbers {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;border-top:1px solid #eef1f5;padding-top:9px}
.ipc-kpi .number {font-weight:800;font-size:21px;color:#18374a;direction:ltr;text-align:right}
.ipc-kpi .meta {font-size:11px;color:#637586}
.ipc-kpi .state {font-size:11px;font-weight:700;margin-top:10px;display:flex;align-items:center;gap:5px}
.ipc-kpi .state i {display:inline-block;width:8px;height:8px;border-radius:50%;background:currentColor}
.ipc-legend {display:flex;gap:12px;flex-wrap:wrap;margin:6px 0 14px;color:#536b78;font-size:12px}
.ipc-legend span {display:flex;align-items:center;gap:5px}
.ipc-legend i {width:9px;height:9px;border-radius:3px;display:inline-block}
@media(max-width:1000px){.ipc-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.ipc-kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.ipc-grid,.ipc-kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.ipc-card,.ipc-kpi{padding:11px}.ipc-card .value{font-size:23px}.ipc-kpi .number{font-size:18px}.ipc-header{padding:18px}.ipc-header h1{font-size:1.35rem!important}.ipc-header .ipc-year{font-size:28px}}
 
.ipc-viz{background:#fff;border:1px solid #dfe7ee;border-radius:15px;padding:16px;margin:8px 0 14px;min-width:0;box-sizing:border-box}
.ipc-viz-unit{font-size:12px;color:#617585;margin-bottom:5px;text-align:right}
.ipc-viz-legend{display:flex;gap:10px 18px;flex-wrap:wrap;justify-content:center;align-items:center;font-size:12px;color:#536b78;margin:12px 0 0}
.ipc-viz-legend span{display:flex;align-items:center;gap:6px}
.ipc-viz-legend i{height:9px;width:9px;border-radius:3px;display:inline-block}
.ipc-viz-empty{background:white;border:1px solid #dfe7ee;border-radius:15px;padding:32px;text-align:center;color:#617585;margin:8px 0}
.ipc-bullet{min-height:215px}
.ipc-bullet-values{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:4px 0 29px}
.ipc-bullet-values span{display:block;font-size:12px;font-weight:700}
.ipc-bullet-values strong{display:block;font-size:19px;color:#18374a;direction:ltr;text-align:right;font-variant-numeric:tabular-nums}
.ipc-bullet-track{direction:ltr;position:relative;height:22px;background:#e8eef2;border-radius:6px;margin:0 8px}
.ipc-bullet-fill{position:absolute;left:0;top:4px;height:14px;background:#3976a3;border-radius:4px}
.ipc-bullet-tick{position:absolute;width:3px;height:36px;top:-7px;transform:translateX(-50%);border-radius:2px}
.ipc-bullet-axis{display:flex;justify-content:space-between;direction:ltr;font-size:10px;color:#617585;margin:10px 8px 0;white-space:nowrap}
.ipc-viz-foot{margin-top:17px;color:#617585;font-size:12px}
.ipc-gauge-card{min-height:215px;display:flex;align-items:center;justify-content:center;gap:18px;flex-wrap:wrap}
.ipc-gauge{direction:ltr;flex:0 0 132px;width:132px;height:132px;border-radius:50%;background:conic-gradient(#137c80 var(--fill),#e6edf2 0);display:grid;place-items:center}
.ipc-gauge>div{width:108px;height:108px;background:white;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ipc-gauge strong{font-size:25px;color:#18374a;font-variant-numeric:tabular-nums}
.ipc-gauge span,.ipc-gauge-details span{font-size:12px;color:#637586}
.ipc-gauge-details{display:flex;flex-direction:column;gap:3px;min-width:110px}
.ipc-gauge-details strong{color:#137c80;font-size:14px;margin-bottom:5px}
.ipc-gauge-details b{font-size:17px;color:#18374a;direction:ltr;text-align:right}
.ipc-matrix-scroll{overflow-x:auto}
.ipc-matrix{width:100%;border-collapse:separate!important;border-spacing:5px!important;table-layout:auto;font-size:12px;border:none!important}
.ipc-matrix th,.ipc-matrix td{border:none!important;padding:2px!important;vertical-align:middle}
.ipc-matrix th{color:#435a6a;font-weight:600;white-space:normal}
.ipc-matrix thead th:not(:first-child){text-align:center;direction:ltr}
.ipc-matrix tbody th{min-width:135px;max-width:260px;line-height:1.4;text-align:right}
.ipc-matrix td span{display:block;min-width:26px;padding:6px 3px;border-radius:5px;text-align:center;font-size:13px;font-weight:700}
@media(max-width:520px){.ipc-viz{padding:10px}.ipc-bullet-values{gap:4px}.ipc-bullet-values strong{font-size:15px}.ipc-bullet-values span{font-size:11px}.ipc-matrix tbody th{min-width:100px;font-size:11px}}

.ipc-bar-group{margin:9px 0 15px}.ipc-bar-label{font-size:13px;font-weight:700;color:#18374a;margin-bottom:6px}.ipc-bar-row{display:flex;align-items:center;gap:9px;margin:6px 0;direction:rtl}.ipc-bar-series{font-size:12px;color:#536b78;flex:0 0 70px}.ipc-bar-track{direction:ltr;background:#e8eef2;height:13px;border-radius:5px;flex:1;min-width:35px;overflow:hidden}.ipc-bar-track i{display:block;height:100%;border-radius:5px}.ipc-bar-row b{min-width:48px;text-align:left;font-size:13px;color:#18374a;direction:ltr;font-variant-numeric:tabular-nums}
.ipc-donut-card{display:flex;align-items:center;justify-content:center;gap:20px;min-height:188px;flex-wrap:wrap}.ipc-donut-legend{flex:1;min-width:120px;font-size:12px;color:#536b78}.ipc-donut-legend>div{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:7px 0;border-bottom:1px solid #edf1f4}.ipc-donut-legend span{display:flex;align-items:center;gap:6px}.ipc-donut-legend i{display:inline-block;width:9px;height:9px;border-radius:3px}.ipc-donut-legend b{color:#18374a}
.ipc-peer-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:4px;direction:ltr}.ipc-peer-row>div{text-align:center;border-radius:6px;padding:10px 4px}.ipc-peer-row strong{display:block;font-size:22px}.ipc-peer-row span{font-size:11px}.ipc-peer-scale{position:relative;display:flex;direction:ltr;margin:22px 5px 6px;height:20px;border-radius:5px}.ipc-peer-scale i{display:block;height:100%}.ipc-peer-scale b{position:absolute;top:-6px;width:3px;height:32px;background:#123c50}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:5px 8px!important;border-radius:8px;line-height:1.45!important}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:rgba(40,143,134,.26)!important}
[data-testid="stMain"] [data-testid="stWidgetLabel"] p{font-size:14px!important;color:#18374a!important;font-weight:600!important}
@media(max-width:520px){.ipc-bar-series{flex-basis:53px;font-size:10px}.ipc-donut-card{gap:12px}.ipc-bar-row b{font-size:12px}}

.ipc-trend-scroll{overflow-x:auto;padding:2px 0 5px;direction:ltr}.ipc-trend-scroll svg{min-width:440px;max-width:100%;height:auto}
[data-testid="stMain"] [role="tablist"]{overflow-x:auto;white-space:nowrap}
[data-testid="stMain"] [role="tab"]{font-size:14px!important;min-height:44px}
[data-testid="stMain"] [role="tab"][aria-selected="true"]{background:#e6f2f2!important;border-radius:8px 8px 0 0}
[data-testid="stMain"] [data-testid="stForm"]{padding:18px!important}
[data-testid="stMain"] [data-testid="stWidgetLabel"] p{line-height:1.6!important}
[data-testid="stMain"] [data-testid="stFormSubmitButton"] button{font-weight:700;min-height:44px}
@media(max-width:520px){.ipc-trend-scroll svg{min-width:410px}[data-testid="stMain"] [data-testid="stForm"]{padding:10px!important}.ipc-card .note{font-size:12px}}
</style>"""
def ipc_date(label,stored="",disabled=False):
    try:
        value=datetime.date.fromisoformat(stored) if stored else None
    except (ValueError,TypeError):
        return st.text_input(label+" YYYY-MM-DD",str(stored or ""),disabled=disabled)
    chosen=st.date_input(label,value=value,min_value=datetime.date(2020,1,1),max_value=datetime.date(2100,12,31),format="YYYY-MM-DD",disabled=disabled)
    return chosen.isoformat() if chosen else ""
def ipc_cards(items):
    html='<div class="ipc-grid">'
    for label,value,note,progress in items:
        html+='<div class="ipc-card"><div class="label">'+escape(str(label))+'</div><div class="value">'+escape(str(value))+'</div><div class="note">'+escape(str(note))+'</div>'
        if progress is not None:html+='<div class="track"><span style="width:'+str(max(0,min(100,progress)))+'%"></span></div>'
        html+='</div>'
    st.markdown(html+'</div>',unsafe_allow_html=True)
def ipc_kpi_cards(items):
    html='<div class="ipc-kpi-grid">'
    for code,name,framework,target,actual,state,unit in items:
        color={"محقق":"#16866a","غير محقق":"#b84646","بانتظار القياس":"#728696","لا نتيجة":"#728696"}.get(state,"#728696")
        html+='<div class="ipc-kpi"><div class="code">'+escape(str(code))+' · '+escape(framework)+'</div><div class="name">'+escape(name)+'</div><div class="numbers"><div><div class="meta">المستهدف</div><div class="number">'+escape(target)+'</div></div><div><div class="meta">النتيجة</div><div class="number">'+escape(actual)+'</div></div></div><div class="meta">'+escape(unit)+'</div><div class="state" style="color:'+color+'"><i></i>'+escape(state)+'</div></div>'
    st.markdown(html+'</div>',unsafe_allow_html=True)
def ipc_pyramid():
    st.markdown("##### مستويات المتابعة والتقارير")
    levels=[("11","مجلس إدارة الشركة","حسب جدول الأعمال · إدارة الأداء",48,"#123c50"),("17","المجلس التأسيسي للقطاع","ربع سنوي · إدارة الأداء",74,"#176572"),("172","اللجنة التنفيذية للقطاع","شهري · التجمع الصحي",100,"#268f86")]
    html='<div class="ipc-viz"><div style="display:flex;flex-direction:column;align-items:center;gap:5px;max-width:660px;margin:10px auto">'
    for count,title,detail,width,color in levels:
        html+='<div style="box-sizing:border-box;background:'+color+';color:white;text-align:center;width:'+str(width)+'%;min-width:168px;padding:13px 20px;clip-path:polygon(13% 0,87% 0,100% 100%,0 100%)"><div style="font-size:25px;font-weight:800;line-height:1.2">'+count+'</div><div style="font-size:13px;font-weight:700;line-height:1.4">'+escape(title)+'</div><div style="font-size:11px;color:#edf8f7;line-height:1.4">'+escape(detail)+'</div></div>'
    html+='</div><div style="display:flex;align-items:center;justify-content:space-between;border-top:1px solid #e6edf2;margin-top:18px;padding-top:12px"><span style="color:#435a6a">نطاق مكافحة العدوى</span><strong style="font-size:25px;color:#137c80">7</strong></div></div>'
    st.markdown(html,unsafe_allow_html=True)
    st.caption("11 و17 و172: قوائم المتابعة المستقلة في منهجية الصحة القابضة، وليست أعداد مؤشرات القسم.")
def ipc_bullet(b,t,n,a,unit,d):
    if t is None:return
    vals=[v for v in (b,t,n,a) if v is not None]
    maximum=max(vals+[0]);limit=100 if unit=="%" and maximum<=100 else max(.01,maximum*1.16) if maximum else 1
    def pos(v):return max(0,min(100,100*v/limit))
    def value(v):return fmt(v)+("%" if unit=="%" and v is not None else "")
    html='<div class="ipc-viz ipc-bullet"><div class="ipc-bullet-values">'
    for label,v,color in (("الأساس",b,"#8595a5"),("الوطني",n,"#b47c19"),("المستهدف",t,"#137c80"),("النتيجة",a,"#3976a3")):
        html+='<div><span style="color:'+color+'">'+escape(label)+'</span><strong>'+escape(value(v))+'</strong></div>'
    html+='</div><div class="ipc-bullet-track">'
    if a is not None:html+='<div class="ipc-bullet-fill" style="width:'+str(pos(a))+'%"></div>'
    for label,v,color in (("الأساس",b,"#8595a5"),("الوطني",n,"#d69b38"),("المستهدف",t,"#137c80")):
        if v is not None:html+='<span class="ipc-bullet-tick" title="'+escape(label+" "+value(v),quote=True)+'" style="left:'+str(pos(v))+'%;background:'+color+'"></span>'
    html+='</div><div class="ipc-bullet-axis">'+''.join('<span>'+escape(value(round(limit*i/4,4)))+'</span>' for i in range(5))+'</div>'
    html+='<div class="ipc-viz-foot">'+("بانتظار القياس" if a is None else "محقق" if (a>=t if d=="up" else a<=t) else "غير محقق")+'</div></div>'
    st.markdown(html,unsafe_allow_html=True)
def ipc_achievement_meter(b,t,a,d,unit):
    value=achieved(b,t,a,d)
    percent=0 if value is None else value
    text="—" if value is None else f"{value:.1f}%"
    state="بانتظار القياس" if value is None else "محقق" if (a>=t if d=="up" else a<=t) else "غير محقق"
    sign=1 if d=="up" else -1
    needed=sign*(t-b) if t is not None and b is not None else None
    progress=sign*(a-b) if a is not None and b is not None else None
    html='<div class="ipc-viz ipc-gauge-card"><div class="ipc-gauge" style="--fill:'+str(percent)+'%"><div><strong>'+escape(text)+'</strong><span>نسبة التحقيق</span></div></div><div class="ipc-gauge-details"><strong>'+escape(state)+'</strong><span>التحسن المطلوب</span><b>'+escape(fmt(needed))+'</b><span>التحسن المتحقق</span><b>'+escape(fmt(progress))+'</b></div></div>'
    st.markdown(html,unsafe_allow_html=True)
    if needed==0 and value is not None:st.caption("حالة ثبات الأساس والمستهدف: قاعدة 100/0 المقترحة.")
def ipc_peer_bands(peer,a,d,unit):
    valid=bool(peer and peer.get("direction")==d and peer.get("source") and all(peer.get(k) is not None for k in ("p12","p23","p34")))
    colors={"1":"#16866a","2":"#92c8b8","3":"#eed8a2","4":"#e7b5b5"}
    labels=["4","3","2","1"] if d=="up" else ["1","2","3","4"]
    if valid:
        p12,p23,p34=(peer[k] for k in ("p12","p23","p34"))
        valid=(p12>=p23>=p34 if d=="up" else p12<=p23<=p34) and min(p12,p23,p34)>=0
    html='<div class="ipc-viz"><div class="ipc-peer-row">'
    for label in labels:
        html+='<div style="background:'+colors[label]+';color:'+("white" if label=="1" else "#18374a")+'"><strong>'+label+'</strong><span>'+("الأفضل" if label=="1" else "الأضعف" if label=="4" else "الشريحة")+'</span></div>'
    html+='</div>'
    if valid:
        thresholds=sorted([p12,p23,p34]);mx=max(thresholds+[a if a is not None else 0])
        limit=100 if unit=="%" and mx<=100 else max(mx*1.12,.01)
        edges=[0]+thresholds+[limit]
        html+='<div class="ipc-peer-scale">'
        for i,label in enumerate(labels):
            html+='<i title="'+escape("الشريحة "+label,quote=True)+'" style="background:'+colors[label]+';width:'+str(100*(edges[i+1]-edges[i])/limit)+'%"></i>'
        if a is not None:html+='<b title="'+escape(fmt(a),quote=True)+'" style="left:'+str(100*a/limit)+'%"></b>'
        html+='</div><div class="ipc-viz-foot">حدود الشرائح: '+escape(" / ".join(fmt(v) for v in thresholds))+' · '+escape(unit)+'</div>'
        html+='<div class="ipc-viz-foot">'+("نتيجة التجمع: "+escape(fmt(a)) if a is not None else "بانتظار القياس")+'</div>'
    else:html+='<div class="ipc-viz-foot">مخطط توضيحي للشرائح؛ بانتظار الحدود المرجعية المعتمدة.</div>'
    st.markdown(html+'</div>',unsafe_allow_html=True)
    if valid and a is not None:st.metric("المسافة إلى الشريحة الأفضل",fmt(max(0,p12-a) if d=="up" else max(0,a-p12)))
def render_operational_plan(connect,user,page=None):
    if not st.session_state.get("authenticated"):
        st.error("تسجيل الدخول مطلوب");return
    editor=user.get("role") in ("admin","head_employee")
    # Employees may submit their own proposals only, not change approved shared records.
    proposal_prefix="proposal:"+str(user.get("id"))+":"
    can_propose=user.get("role")=="employee" and user.get("id") is not None
    conn=connect()
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS ipc27_records (k TEXT PRIMARY KEY, payload TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1)")
        conn.execute("CREATE TABLE IF NOT EXISTS ipc27_audit (id INTEGER PRIMARY KEY AUTOINCREMENT, k TEXT, actor TEXT, stamp TEXT, revision INTEGER)")
        conn.commit()
        records={r[0]:(json.loads(r[1]),r[2]) for r in conn.execute("SELECT k,payload,revision FROM ipc27_records")}
    finally: conn.close()
    def get(k):return records.get(k,({},0))[0]
    def save(k,data):
        own_proposal=can_propose and k in {proposal_prefix+str(item[0])+":"+str(period) for item in KPIS for period in (1,2,3,4,"Y")}
        if not st.session_state.get("authenticated") or not (editor or own_proposal):
            st.error("لا توجد صلاحية");return
        c=connect()
        try:
            c.execute("BEGIN IMMEDIATE")
            actual=c.execute("SELECT revision FROM ipc27_records WHERE k=?",(k,)).fetchone()
            rev=actual[0] if actual else 0
            if rev!=records.get(k,({},0))[1]:
                raise ValueError("تغير السجل؛ أعد تحميل الصفحة")
            c.execute("INSERT OR REPLACE INTO ipc27_records(k,payload,revision) VALUES(?,?,?)",(k,json.dumps(data,ensure_ascii=False),rev+1))
            c.execute("INSERT INTO ipc27_audit(k,actor,stamp,revision) VALUES(?,?,?,?)",(k,str(user.get("id")),datetime.datetime.now(datetime.timezone.utc).isoformat(),rev+1))
            c.commit()
            st.session_state["ipc27_notice"]="تم حفظ التحديث"
        except Exception as e:
            c.rollback();st.error(str(e));return
        finally:c.close()
        st.rerun()
    def saudi_today():return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).date()
    def cfg(k):
        raw=get("kpi:"+str(k[0]))
        b,n,t,qs,printed,goal=PLAN_VALUES[k[0]]
        x=dict(raw)
        # The department's source takes precedence; preserve old database records without overwriting.
        x.update({"b":b,"n":n,"plan_t":t,"plan_q":qs,"plan_printed":printed,"plan_goal":goal,"direction":k[6],"fallback":False})
        x["measurement_verified"]=bool(raw.get("verified") and raw.get("plan_version")==PLAN_VERSION and raw.get("direction")==k[6] and raw.get("card") and raw.get("unit") and "تحدد" not in raw.get("unit",""))
        if not x["measurement_verified"]:
            x.update({"mode":k[8],"factor":k[9],"unit":k[7]})
        return x
    def direction(k):return k[6]
    def comparable_period(k):
        x=cfg(k)
        return x.get("mode")!="count" or (k[0]==62 and x.get("n")==0 and all(t==0 for t in x["plan_q"]))
    def ready_for_approval(k):
        x=cfg(k)
        # Source selection does not equal signed regulatory approval or full-year baseline validation.
        return bool(x.get("measurement_verified") and x.get("baseline_complete") and saudi_today()>=datetime.date(2027,1,1) and x.get("baseline_source") and x.get("national_source") and x.get("reference_source") and x.get("r") is not None and x.get("reconciliation") and (x.get("mode")!="count" or all(v==0 for v in [x["n"],x["plan_t"]]+x["plan_q"])))
    def result(k,months,period):
        x=cfg(k)
        if not x.get("measurement_verified"):return None
        mode=x.get("mode",k[8]); num=k[0]
        if mode=="direct":
            return get(f"direct:{num}:{period}").get("a")
        vals=[get(f"month:{num}:{m}") for m in months]
        if not vals or any(v.get("n") is None for v in vals):return None
        total=sum(v["n"] for v in vals)
        if mode=="count":return total
        if any(v.get("d") is None for v in vals):return None
        den=sum(v["d"] for v in vals)
        return total/den*x.get("factor",k[9]) if den>0 else None
    def quarter(k,q):
        return result(k,range(q*3-2,q*3+1),f"Q{q}")
    def annual(k):return result(k,range(1,13),"Y")
    def final(k):return PLAN_VALUES[k[0]][2]
    def trend_rows(k):
        x=cfg(k); rows=[{"period":"2026","series":"المستهدف","value":x["b"]}]
        for q in range(1,5):
            p=f"Q{q}"
            rows.extend([{"period":p,"series":"المستهدف","value":qtargets(x,direction(k))[q-1]},{"period":p,"series":"النتيجة","value":quarter(k,q)}])
            if comparable_period(k):rows.append({"period":p,"series":"الوطني","value":x["n"]})
        if x["plan_goal"]!=x["plan_t"]:rows.append({"period":"Q4","series":"حد الهدف النصي","value":x["plan_goal"]})
        return rows
    def goal_status(k,a,t):
        if a is None or t is None:return "لا نتيجة قابلة للتقييم"
        return "محقق" if (a>=t if direction(k)=="up" else a<=t) else "غير محقق"
    def annual_goal_rows():
        rows=[]
        for k in KPIS:
            b,n,t,qs,printed,g=PLAN_VALUES[k[0]]
            a=annual(k)
            rows.append({"الرمز":k[1],"المؤشر":k[4],"الأساس في الملف":b,"الوطني في الملف":n,"السنوي في الجدول":t,"الحد في نص الهدف":g,"الفرق (جدول − نص)":round(t-g,4),"النتيجة السنوية":a,"بلوغ الجدول":goal_status(k,a,t),"بلوغ نص الهدف":goal_status(k,a,g),"مرجع":PLAN_SOURCE})
        return rows
    def approval_current():
        a=get("approval")
        return bool(a.get("decision") and a.get("source_version")==PLAN_VERSION and all(a.get(v) for v in ("sector","ceo","prepared","plan_version","submission_owner","contact","signatures","rec","approved","coordinator")) and all(ok for _,ok in readiness_checks()))
    def status(k,q):
        x=cfg(k);t=qtargets(x,direction(k))[q-1];a=quarter(k,q)
        if a is None:return "⚪ لا بيانات"
        if t is None:return "⚪ دون مستهدف"
        return "🟢 محقق" if (a>=t if direction(k)=="up" else a<=t) else "🔴 فجوة"
    def deviation_rows():
        rows=[]
        for k in KPIS:
            x=cfg(k);d=direction(k);sign=1 if d=="up" else -1
            for p in (1,2,3,4,"Y"):
                yearly=p=="Y";t=final(k) if yearly else qtargets(x,d)[p-1]
                a=annual(k) if yearly else quarter(k,p)
                prev=quarter(k,p-1) if not yearly and p>1 else None
                n=x.get("n");g=x["plan_goal"] if yearly else None
                regulatory=("QFR" in k[2] or "SOF" in k[2])
                applicable=regulatory and (yearly or comparable_period(k))
                gap=max(0,sign*(t-a)) if a is not None and t is not None else None
                national_gap=max(0,sign*(n-a)) if applicable and a is not None and n is not None else None
                narrative_gap=max(0,sign*(g-a)) if g is not None and a is not None else None
                reasons=[]
                if gap is not None and gap>1e-10:reasons.append("عدم بلوغ المستهدف")
                if national_gap is not None and national_gap>1e-10:reasons.append("عدم الالتزام الوطني")
                if narrative_gap is not None and narrative_gap>1e-10:reasons.append("عدم بلوغ نص الهدف السنوي")
                if a is not None and prev is not None and sign*(a-prev)<-1e-10:reasons.append("تراجع عن الربع السابق")
                endm=12 if yearly else p*3
                end=datetime.date(2027,endm,calendar.monthrange(2027,endm)[1])
                key=f"car:{k[0]}:{p}";v=get(key)
                if a is None and saudi_today()>end:reasons.append("نتيجة غير متاحة؛ تحقق من دورية القياس")
                state=v.get("status","غير مسجل")
                follow=v.get("follow_value")
                ft=v.get("follow_target")
                fn=v.get("follow_national")
                fg=v.get("follow_goal")
                recovery=None
                if follow is not None and ft is not None and v.get("follow_source") and v.get("follow_date"):
                    recovery=sign*(follow-ft)>=-1e-10 and (fn is None or sign*(follow-fn)>=-1e-10) and (fg is None or sign*(follow-fg)>=-1e-10)
                    if "تراجع عن الربع السابق" in reasons and a is not None:recovery=recovery and sign*(follow-a)>1e-10
                recovered=state=="مغلق" and recovery is True
                overdue=False
                if v.get("due") and not recovered:
                    try:overdue=datetime.date.fromisoformat(v["due"])<saudi_today()
                    except ValueError:pass
                if reasons or v:
                    rows.append({"_key":key,"_id":k[0],"_period":p,"المؤشر":k[4],"الرمز":k[1],"الفترة":"السنة" if yearly else f"Q{p}","النتيجة":a,"المستهدف":t,"الفجوة":round(gap,6) if gap is not None else None,"التحقيق %":achieved(x.get("b"),t,a,d),"الالتزام الوطني":"غير منطبق" if not regulatory else "غير قابل للتقييم" if national_gap is None else "غير ملتزم" if national_gap>1e-10 else "ملتزم","الحد النصي":g,"سبب التنبيه":"؛ ".join(reasons) or "متابعة مسجلة","المسبب":v.get("cause",""),"الإجراء":v.get("action",""),"المالك":v.get("owner",""),"الموعد":v.get("due",""),"الحالة":state,"استعادة الأداء":"متحقق بعد التحقق" if recovered else "لم يثبت التعافي","متأخر":"نعم" if overdue else "لا","المبادرة":v.get("project",""),"نوع المورد":v.get("resource_type",""),"الكمية والوصف":v.get("resource_detail",""),"التمويل":v.get("funding",""),"التقديري الإضافي (ر.س)":v.get("estimate"),"المعتمد الإضافي (ر.س)":v.get("budget"),"الفعلي الإضافي (ر.س)":v.get("spent"),"فرق التكلفة (فعلي − معتمد)":round(v["spent"]-v["budget"],2) if v.get("spent") is not None and v.get("budget") is not None else None,"مرجع التكلفة":v.get("finance_ref",""),"نتيجة التحقق اللاحق":follow,"مستهدف التحقق":ft,"الوطني للتحقق":fn,"الهدف النصي للتحقق":fg,"تاريخ التحقق":v.get("follow_date",""),"مرجع التحقق":v.get("follow_source",""),"دليل الإنجاز":v.get("evidence","")})
        return rows
    def public_deviations():
        return [{k:v for k,v in row.items() if not k.startswith("_")} for row in deviation_rows()]
    def readiness_checks():
        reviews=get("readiness:review")
        if reviews.get("source_version")!=PLAN_VERSION:reviews={}
        linked=all(any(p[1]==g[0] for p in PROJECTS) and bool(g[1]) for g in GOALS)
        resource_count=sum(bool(get("resource:"+p[0]).get("qty")) and bool(get("resource:"+p[0]).get("funding")) for p in PROJECTS)
        return [
            ("المرجعيات السبعة من الملف الرئيسي",len(STRATEGIC)==7),
            ("ربط الأهداف والمؤشرات والمبادرات",linked and bool(reviews.get("links"))),
            ("خطوط الأساس والمستهدفات والمسارات الربعية",all(ready_for_approval(k) for k in KPIS)),
            ("ملاك المبادرات والمخرجات والمعالم",bool(reviews.get("projects"))),
            ("الموارد والمواءمة المالية",resource_count==len(PROJECTS) and bool(reviews.get("financial"))),
            ("معالجة المخاطر المرتفعة",bool(reviews.get("risks"))),
            ("محضر المراجعة الداخلية",bool(reviews.get("evidence")))
        ]
    def milestones():
        return [(p,q,get(f"milestone:{p[0]}:{q}")) for p in PROJECTS for q in range(1,5)]
    st.markdown(IPC_STYLE,unsafe_allow_html=True)
    if st.session_state.pop("ipc27_notice",None):st.success("تم حفظ التحديث")
    if page not in IPC_PAGES:
        with st.sidebar:
            st.markdown("#### أقسام الخطة التشغيلية")
            page=st.radio("أقسام الخطة التشغيلية",IPC_PAGES,format_func=lambda p:IPC_NAV_LABELS[p],key="ipc27_page",label_visibility="collapsed")
    st.markdown('<div class="ipc-header"><div><div class="ipc-kicker">QASSIM HEALTH CLUSTER · IPC</div><h1>الخطة التشغيلية لمكافحة العدوى</h1><div class="ipc-sub">'+escape(IPC_NAV_LABELS[page][4:])+' · تجمع القصيم الصحي</div></div><div class="ipc-year">2027</div></div>',unsafe_allow_html=True)
    if page=="القيادة":
        q=st.radio("الفترة",[1,2,3,4],format_func=lambda q:f"Q{q}",horizontal=True,key="ipc27_dashq")
        ms=milestones();done=sum(v.get("status")=="مكتمل" for _,_,v in ms)
        ready=sum(final(k) is not None for k in KPIS)
        measured=sum(quarter(k,q) is not None for k in KPIS)
        gaps=sum(status(k,q).startswith("🔴") for k in KPIS)
        documented=sum(ready_for_approval(k) for k in KPIS)
        ipc_cards([("المؤشرات",f"{ready}/7","المستهدفات من الملف الرئيسي",100*ready/7),("النتائج المسجلة",f"{measured}/7",f"الربع {q} · تغطية القياس",100*measured/7),("إنجاز المبادرات",f"{done}/56","معالم مكتملة من الخطة المقترحة",100*done/56),("جاهزية الرفع",f"{documented}/7","مؤشرات مكتملة التوثيق",100*documented/7)])
        st.subheader("المؤشرات | Q"+str(q))
        cards=[]
        for k in KPIS:
            x=cfg(k);t=qtargets(x,direction(k))[q-1];a=quarter(k,q)
            state=("غير مستحق بعد" if saudi_today()<=datetime.date(2027,q*3,calendar.monthrange(2027,q*3)[1]) else "بانتظار القياس") if a is None else "محقق" if status(k,q).startswith("🟢") else "غير محقق"
            unit=x.get("unit","قيمة المؤشر");unit="الوحدة حسب البطاقة" if "تحدد" in unit else unit;suffix="%" if k[0]==52 else ""
            cards.append((k[0],k[4],k[2],fmt(t)+suffix,fmt(a)+suffix if a is not None else "—",state,unit))
        ipc_kpi_cards(cards)
        st.subheader("مسار الأداء")
        chart_k=st.selectbox("عرض مسار المؤشر",KPIS,format_func=lambda k:f"{k[0]} · {k[4]}",key="ipc27_dash_chart_k")
        ipc_trend(trend_rows(chart_k),"المسار الربعي من الملف الرئيسي مقابل النتائج",cfg(chart_k).get("unit","قيمة المؤشر"))
        st.caption("2026: خط الأساس · Q1–Q4: المستهدفات والنتائج")
        l,r=st.columns(2)
        with l:
            ipc_donut([{"label":"محقق","value":sum(status(k,q).startswith("🟢") for k in KPIS)},{"label":"غير محقق","value":gaps},{"label":"لا نتيجة","value":7-measured}],"حالة المؤشرات في الربع")
        with r:
            ipc_donut([{"label":state,"value":sum(v.get("status","لم يبدأ")==state for _,_,v in ms)} for state in ("مكتمل","جارٍ","متعثر","لم يبدأ")],"حالة المعالم التنفيذية")
        with st.expander("تفاصيل نسبة التحقيق"):
            ipc_bars([{"label":k[4],"value":achieved(cfg(k).get("b"),qtargets(cfg(k),direction(k))[q-1],quarter(k,q),direction(k))} for k in KPIS],"نسبة تحقيق المستهدف لكل مؤشر","%")
        with st.expander("الجدول السنوي والربعي من الملف الرئيسي"):
            st.subheader("المستهدفات السنوية والربعية | الملف الرئيسي")
            st.dataframe([{"المؤشر":k[4],"الأساس 2026":PLAN_VALUES[k[0]][0],"الوطني":PLAN_VALUES[k[0]][1],"مستهدف 2027":PLAN_VALUES[k[0]][2],"Q1":PLAN_VALUES[k[0]][3][0],"Q2":PLAN_VALUES[k[0]][3][1],"Q3":PLAN_VALUES[k[0]][3][2],"Q4":PLAN_VALUES[k[0]][3][3],"النتيجة السنوية":annual(k)} for k in KPIS],hide_index=True,use_container_width=True)
            st.caption("خط أساس 2026 بانتظار توثيق الإقفال السنوي.")
            st.markdown("##### تقييم بلوغ الأهداف السنوية والحدود النصية")
            st.dataframe(annual_goal_rows(),hide_index=True,use_container_width=True)
            st.caption("التقييم مستقل للجدول ونص الهدف؛ في المؤشر 63 قد يتحقق الجدول دون تحقق النص.")
        ratios=[achieved(cfg(k).get("b"),qtargets(cfg(k),direction(k))[q-1],quarter(k,q),direction(k)) for k in KPIS]
        available=[v for v in ratios if v is not None]
        regulatory=[k for k in KPIS if "QFR" in k[2] or "SOF" in k[2]]
        comparable=[k for k in regulatory if comparable_period(k) and cfg(k).get("n") is not None and quarter(k,q) is not None]
        compliant=[k for k in comparable if (quarter(k,q)>=cfg(k)["n"] if direction(k)=="up" else quarter(k,q)<=cfg(k)["n"])]
        c=st.columns(3)
        c[0].metric("تحقيق متساوي الأوزان",f"{sum(available)/len(available):.1f}%" if len(available)==len(KPIS) else "غير مكتمل")
        c[1].metric("الالتزام الوطني",f"{len(compliant)}/{len(comparable)}" if comparable else "لا قياس")
        c[2].metric("فجوات الفترة",gaps if any(qtargets(cfg(k),direction(k))[q-1] is not None and quarter(k,q) is not None for k in KPIS) else "لا قياس")
        st.caption(f"تغطية احتساب التحقيق: {len(available)}/7؛ الالتزام يغطي {len(comparable)}/{len(regulatory)} من المؤشرات التنظيمية. لا يُعرض متوسط كلي ناقص على أنه نتيجة الخطة.")
        st.progress(done/56,text=f"إنجاز المعالم: {done} من 56")
        rows=[]
        for k in KPIS:
            x=cfg(k);a=quarter(k,q);t=qtargets(x,direction(k))[q-1];ac=achieved(x.get("b"),t,a,direction(k))
            rows.append({"المؤشر":f"{k[0]} · {k[4]}","اتجاه":"↑" if direction(k)=="up" else "↓" if direction(k)=="down" else "غير مؤكد","الأساس":fmt(x.get("b")),"المستهدف":fmt(t),"النتيجة":fmt(a),"التحقيق":fmt(ac),"الحالة":status(k,q)})
        with st.expander("تفاصيل تقييم المؤشرات"):
            st.dataframe(rows,use_container_width=True,hide_index=True)
            st.subheader("المؤشرات التي تحتاج تدخلاً")
            st.caption("انتقل إلى صفحة الانحرافات والتكلفة لتوثيق الأسباب والإجراءات والموارد والتحقق من الأثر.")
            for k in KPIS:
                if status(k,q).startswith("🔴"):st.warning(f"{k[4]}: فجوة مستهدف — راجع خطة التصحيح ومسبب الانحراف")
            overdue=[(p,q) for p,q,v in ms if v.get("status")!="مكتمل" and datetime.date(2027,q*3,calendar.monthrange(2027,q*3)[1])<datetime.date.today()]
            st.write(f"المعالم المتأخرة: {len(overdue)} | مؤشرات بلا نتيجة ربعية: {7-measured}")
            st.caption("عدد الفجوات يقتصر على المؤشرات ذات نتيجة ومستهدف قابلين للمقارنة.")
        # Operational command center: make work due and actual coverage visible separately.
        with st.expander("التنبيهات وأولويات التدخل"):
            st.subheader("أولويات التدخل والإجراءات التصحيحية")
            today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).date()
            actionable=[]
            for k in KPIS:
                x=cfg(k);a=quarter(k,q);previous=quarter(k,q-1) if q>1 else None
                t=qtargets(x,direction(k))[q-1];n=x.get("n")
                bad=status(k,q).startswith("🔴")
                worsening=previous is not None and a is not None and (a<previous if direction(k)=="up" else a>previous)
                national_gap=comparable_period(k) and a is not None and n is not None and ("QFR" in k[2] or "SOF" in k[2]) and (a<n if direction(k)=="up" else a>n)
                car=get(f"car:{k[0]}:{q}")
                reasons=[]
                if bad:reasons.append("فجوة المستهدف")
                if worsening:reasons.append("تراجع عن الربع السابق")
                if national_gap:reasons.append("فجوة الالتزام الوطني")
                if reasons:
                    actionable.append({"المؤشر":k[4],"الملاحظة":"؛ ".join(reasons),"المالك المقترح":next(g[3] for g in GOALS if g[0]==k[5]),"الإجراء التصحيحي":car.get("status") or "غير مسجل","موعد التصحيح":car.get("due","—")})
            risk_rows=[]
            for rid,project,title,prob,impact,mitigation,owner in RISKS:
                v=get("risk:"+rid);score=v.get("prob",prob)*v.get("impact",impact)
                if not v.get("closed") and score>=15:
                    risk_rows.append({"الخطر":title,"الدرجة":score,"المبادرة":project,"المالك":owner,"المعالجة":mitigation})
            overdue_cars=[]
            for k in KPIS:
                for i in range(1,5):
                    v=get(f"car:{k[0]}:{i}")
                    if v.get("due") and v.get("status")!="مغلق":
                        try:
                            if datetime.date.fromisoformat(v["due"])<today:overdue_cars.append({"المؤشر":k[4],"الربع":i,"الإجراء":v.get("action",""),"المالك":v.get("owner",""),"الموعد":v["due"]})
                        except ValueError:pass
            c=st.columns(3)
            c[0].metric("تنبيهات أداء الربع",len(actionable))
            c[1].metric("مخاطر مرتفعة مفتوحة",len(risk_rows))
            c[2].metric("تصحيحات متأخرة",len(overdue_cars))
            st.caption("وفق نموذج تطوير الخطة: مرتفع 15 فأكثر، متوسط 8–14، منخفض 7 فأقل. لا يعتبر غياب القياس أداءً سليماً.")
            if actionable:st.dataframe(actionable,use_container_width=True,hide_index=True)
            if risk_rows:
                st.markdown("##### المخاطر المرتفعة المفتوحة")
                st.dataframe(sorted(risk_rows,key=lambda v:v["الدرجة"],reverse=True),use_container_width=True,hide_index=True)
            if overdue_cars:
                st.markdown("##### الإجراءات التصحيحية المتأخرة")
                st.dataframe(overdue_cars,use_container_width=True,hide_index=True)
        with st.expander("متابعة المبادرات والمعالم التنفيذية"):
            st.subheader("خريطة الإنجاز الربعية")
            progress=[]
            for p in PROJECTS:
                row={"المبادرة":p[0]+" · "+p[2],"المالك":p[3]}
                for i in range(1,5):
                    v=get(f"milestone:{p[0]}:{i}")
                    state=v.get("status","لم يبدأ")
                    due=datetime.date(2027,i*3,calendar.monthrange(2027,i*3)[1])
                    row[f"Q{i}"]="✅ مكتمل" if state=="مكتمل" else ("🔴 متأخر" if due<today else ("🟠 متعثر" if state=="متعثر" else ("🔵 جارٍ" if state=="جارٍ" else "⚪ لم يبدأ")))
                progress.append(row)
            ipc_matrix([{"label":p["المبادرة"],"period":f"Q{i}","state":p[f"Q{i}"].split(" ",1)[-1]} for p in progress for i in range(1,5)],"خريطة حرارية لإنجاز المبادرات",["Q1","Q2","Q3","Q4"],[p["المبادرة"] for p in progress])
            st.dataframe(progress,use_container_width=True,hide_index=True)
        with st.expander("تغطية الرصد الشهري"):
            st.subheader("اكتمال الرصد الشهري | 84 خانة قياس")
            coverage=[]
            for k in KPIS:
                row={"المؤشر":k[4]}
                for m in range(1,13):
                    a=result(k,[m],str(m))
                    due=datetime.date(2027,m,calendar.monthrange(2027,m)[1])
                    row[str(m)]=fmt(a) if a is not None else ("— لم ترد نتيجة" if due<today else "غير مستحق بعد")
                coverage.append(row)
            st.caption("الاستحقاق هنا نهاية الشهر لأغراض المتابعة الداخلية، وليس موعد الإبلاغ التنظيمي. قد تختلف دورية المؤشر حسب بطاقته.")
            ipc_matrix([{"label":k[4],"period":str(m),"state":"متوفر" if result(k,[m],str(m)) is not None else "لم ترد نتيجة" if saudi_today()>datetime.date(2027,m,calendar.monthrange(2027,m)[1]) else "غير مستحق"} for k in KPIS for m in range(1,13)],"خريطة تغطية الرصد الشهري",[str(m) for m in range(1,13)],[k[4] for k in KPIS])
            st.dataframe(coverage,use_container_width=True,hide_index=True)
        with st.expander("دورة إدارة الخطة"):
            ipc_flow([("الأهداف","SO / OO"),("المستهدفات","7 مؤشرات"),("التنفيذ","المبادرات"),("القياس","النتائج"),("التصحيح","الانحراف والتكلفة"),("التحقق","الأثر والتقرير")])
    elif page=="التحليل التنفيذي":
        period=st.selectbox("فترة التحليل",[1,2,3,4,"Y"],format_func=lambda p:"عام 2027" if p=="Y" else "Q"+str(p),key="ipc27_analytics_period")
        selected_k=st.selectbox("المؤشر",KPIS,format_func=lambda k:f"{k[0]} · {k[4]}",key="ipc27_analytics_k")
        x=cfg(selected_k);d=direction(selected_k)
        a=annual(selected_k) if period=="Y" else quarter(selected_k,period)
        t=final(selected_k) if period=="Y" else qtargets(x,d)[period-1]
        n=x.get("n");b=x.get("b");unit=x.get("unit","قيمة المؤشر");reg=("QFR" in selected_k[2] or "SOF" in selected_k[2]) and (period=="Y" or comparable_period(selected_k))
        score=achieved(b,t,a,d)
        sign=1 if d=="up" else -1
        ipc_cards([("خط الأساس",fmt(b),"2026",None),("مستهدف الفترة",fmt(t),"2027",None),("النتيجة",fmt(a),"قياس موثق" if a is not None else "بانتظار القياس",None),("نسبة التحقيق",fmt(score)+"%" if score is not None else "—","التحسن المحقق ÷ المطلوب",score)])
        tabs=st.tabs(["الأداء","التحقيق والالتزام","المعيار المقارن","أدوات التخطيط"])
        with tabs[0]:
            ipc_trend(trend_rows(selected_k),"مسار المؤشر",unit)
            left,right=st.columns(2)
            with left:
                st.markdown("##### مقارنة القيم")
                ipc_bullet(b,t,n if period=="Y" or comparable_period(selected_k) else None,a,unit,d)
            with right:
                st.markdown("##### نسبة التحقيق")
                ipc_achievement_meter(b,t,a,d,unit)
            st.markdown("##### خريطة الأداء الربعية")
            matrix=[]
            for k in KPIS:
                for q in range(1,5):
                    v=quarter(k,q);tt=qtargets(cfg(k),direction(k))[q-1]
                    state="غير مستحق" if v is None and saudi_today()<=datetime.date(2027,q*3,calendar.monthrange(2027,q*3)[1]) else "لا نتيجة" if v is None else goal_status(k,v,tt)
                    matrix.append({"label":k[4],"period":f"Q{q}","state":state})
            ipc_matrix(matrix,"",["Q1","Q2","Q3","Q4"],[k[4] for k in KPIS])
            st.download_button("تنزيل مصفوفة الأداء CSV",csv_bytes(matrix),"IPC2027-performance-matrix.csv","text/csv")
        with tabs[1]:
            report=[];comp=[]
            for k in KPIS:
                z=cfg(k);dd=direction(k);aa=annual(k) if period=="Y" else quarter(k,period);tt=final(k) if period=="Y" else qtargets(z,dd)[period-1];nn=z.get("n")
                aa_score=achieved(z.get("b"),tt,aa,dd)
                report.append({"المؤشر":k[4],"المستهدف":tt,"النتيجة":aa,"التحقيق %":aa_score,"الحالة":goal_status(k,aa,tt)})
                if "QFR" in k[2] or "SOF" in k[2]:
                    ok=(period=="Y" or comparable_period(k)) and aa is not None and nn is not None
                    state="ملتزم" if ok and (aa>=nn if dd=="up" else aa<=nn) else "غير ملتزم" if ok else "لا نتيجة قابلة للتقييم"
                    comp.append({"المؤشر":k[4],"الوطني":nn,"النتيجة":aa,"الحالة":state})
            valid=[r["التحقيق %"] for r in report if r["التحقيق %"] is not None]
            checked=[r for r in comp if r["الحالة"] in ("ملتزم","غير ملتزم")]
            l,r=st.columns(2)
            with l:
                st.markdown("##### تقرير التحقيق")
                st.metric("التحقيق متساوي الأوزان",fmt(sum(valid)/len(valid))+"%" if len(valid)==len(KPIS) else "—")
                st.caption(f"تغطية القياس {len(valid)}/{len(KPIS)}")
                ipc_bars([{"label":z["المؤشر"],"value":z["التحقيق %"]} for z in report],"التحقيق حسب المؤشر","%")
                st.dataframe(report,hide_index=True,use_container_width=True)
                st.download_button("تقرير التحقيق CSV",csv_bytes(report),"IPC2027-achievement-selected.csv","text/csv")
            with r:
                st.markdown("##### تقرير الالتزام التنظيمي")
                st.metric("المؤشرات الملتزمة",f"{sum(z['الحالة']=='ملتزم' for z in checked)}/{len(checked)}" if checked else "—")
                st.caption(f"تغطية التقييم {len(checked)}/{len(comp)} · QFR / SOF")
                ipc_donut([{"label":state,"value":sum(z["الحالة"]==state for z in comp)} for state in ("ملتزم","غير ملتزم","لا نتيجة قابلة للتقييم")],"حالة الالتزام")
                st.dataframe(comp,hide_index=True,use_container_width=True)
                st.download_button("تقرير الالتزام CSV",csv_bytes(comp),"IPC2027-compliance-selected.csv","text/csv")
        with tabs[2]:
            matched=next((row for row in WAQAYA_2025 if row[6]==selected_k[0]),None)
            if matched:
                st.markdown("##### المقارنة الوطنية | وقاية 2025")
                ipc_cards([("مرجع وقاية",fmt(matched[3]),matched[1],None),("الوطني في الخطة",fmt(n),"2027",None),("مستهدف الفترة",fmt(t),"2027",None),("الأساس",fmt(b),"2026",None)])
                st.caption("تطابق رقمي؛ تحقق من نطاق العناية ووحدة المعدل قبل المقارنة بنتيجة التجمع.")
            elif selected_k[0]==61:
                st.caption("VAE للبالغين: 2.57 في البيانات المرسلة؛ لا يستخدم بديلاً عن PVAP أو مستهدف QFR-35.")
            st.markdown("##### موقع التجمع بين الشرائح")
            peer=get("peer:"+str(selected_k[0]))
            ipc_peer_bands(peer,a,d,unit)
            st.caption("أدخل حدود الشرائح ومصدرها في المؤشرات والمستهدفات. لا تستخدم نتيجة الأساس كأنها نتيجة 2027.")
        with tabs[3]:
            st.markdown("##### منهجية احتساب المستهدف | 15%")
            ipc_flow([("خط الأساس",fmt(b)),("المستهدف الوطني",fmt(n)),("إغلاق 15% من الفجوة","إلى القيمة المرجعية"),("المسار الربعي","وفق الجدول الرئيسي")])
            ref=x.get("r")
            if ref is not None and x.get("reference_source") and x.get("measurement_verified"):
                raw,adjusted=target(b,n,ref,d)
                ipc_cards([("القيمة المرجعية",fmt(ref),"المصدر المسجل",None),("15% من الفجوة",fmt(abs(.15*(ref-b))),unit,None),("المحسوب بعد الوطني",fmt(adjusted),"مراجعة حسابية",None),("المستهدف في الخطة",fmt(x["plan_t"]),"لا يتغير تلقائياً",None)])
                if (ref<b and d=="up") or (ref>b and d=="down"):st.warning("القيمة المرجعية المسجلة تخالف اتجاه التحسين؛ تحقق منها.")
                if abs(adjusted-x["plan_t"])>1e-9:st.caption("يوجد فرق بين الحساب والجدول الرئيسي؛ يراجع في بطاقة المؤشر.")
            else:
                st.caption("القيمة المرجعية الرسمية غير مكتملة؛ لا يعاد حساب المستهدف المعتمد للتخطيط.")
            st.divider()
            st.markdown("##### محاكي استعادة الأداء")
            st.caption("محاكاة فقط؛ لا تحفظ النتائج أو تغيّر المستهدف.")
            val=st.number_input("نتيجة افتراضية بنفس الوحدة",min_value=0.0,max_value=100.0 if unit=="%" else None,value=float(a if a is not None else b),step=.01,format="%.4f",key="ipc27_analytics_scenario_"+str(selected_k[0]))
            gap=max(0,sign*(t-val))
            sim_score=achieved(b,t,val,d)
            ipc_cards([("المستهدف",fmt(t),unit,None),("الفجوة المتبقية",fmt(gap),unit,None),("التحقيق الافتراضي",fmt(sim_score)+"%" if sim_score is not None else "—","محاكاة",sim_score),("الالتزام الافتراضي","ملتزم" if reg and sign*(val-n)>=0 else "غير ملتزم" if reg else "غير منطبق","الوطني",None)])
            ipc_bullet(b,t,n if reg else None,val,unit,d)
            ipc_achievement_meter(b,t,val,d,unit)
            st.markdown("##### تحليل أثر الموارد الإضافية")
            budget=st.number_input("تكلفة تدخل افتراضية (ر.س)",min_value=0.0,value=0.0,step=500.0,key="ipc27_analytics_budget")
            before=st.number_input("نتيجة قبل التدخل (افتراضية)",min_value=0.0,max_value=100.0 if unit=="%" else None,value=float(a if a is not None else b),step=.01,format="%.4f",key="ipc27_analytics_before_"+str(selected_k[0]))
            improvement=sign*(val-before)
            st.metric("التكلفة لكل وحدة تحسن",fmt(budget/improvement)+" ر.س" if improvement>0 else "—")
            st.caption("حساب سيناريو تخطيطي، لا يمثل وفراً مالياً أو تكلفة سريرية للعدوى.")
    elif page=="الأهداف والمبادرات":
        st.subheader("خريطة الأهداف الاستراتيجية والتشغيلية")
        ipc_flow([("المرجعيات","7 أهداف استراتيجية"),("الأهداف التشغيلية","7 أهداف"),("المؤشرات","7 مؤشرات"),("المبادرات","14 مقترحة"),("المعالم","56 معلم")])
        st.caption("الأهداف المعتمدة للتخطيط والمبادرات التنفيذية المقترحة.")
        st.markdown("#### المرجعيات والأهداف الاستراتيجية")
        st.dataframe([{"الرمز":so,"المصدر":source,"المتطلب المرجعي":name,"المؤشر":num,"مرجع الوثيقة":next(k[1]+" · "+k[2] for k in KPIS if k[0]==num)} for so,num,source,name in STRATEGIC],hide_index=True,use_container_width=True)
        st.markdown("#### الأهداف التشغيلية لعام 2027")
        st.dataframe([{"الرمز":g[0],"الهدف الاستراتيجي":STRATEGIC[i][0],"الهدف التشغيلي":g[2],"النتيجة المطلوبة":g[5],"المالك":g[3],"الأولوية":"عالية"} for i,g in enumerate(GOALS)],hide_index=True,use_container_width=True)
        for i,g in enumerate(GOALS):
            with st.expander(f"{g[0]} | {g[2]}"):
                st.write(f"{STRATEGIC[i][0]} · {g[4]} · المالك: {g[3]}")
                st.write(g[5])
                st.write("المبادرات المقترحة: "+"، ".join(p[0]+" "+p[2] for p in PROJECTS if p[1]==g[0]))
        st.caption("المساران OO-08 وOO-09 رموز داخلية تاريخية للمبادرات المساندة؛ لا يعدان هدفين من الملف الرئيسي ولا يدخلان في نموذج الرفع.")
        map_goal=st.selectbox("عرض الارتباط الاستراتيجي والتشغيلي",GOALS,format_func=lambda g:g[0]+" · "+g[2],key="ipc27_goal_diagram")
        i=GOALS.index(map_goal)
        ipc_flow([(STRATEGIC[i][0],STRATEGIC[i][3]),(map_goal[0],map_goal[2]),("المؤشر",map_goal[4]),("المبادرات","، ".join(p[0] for p in PROJECTS if p[1]==map_goal[0]))])
        ipc_bars([{"label":p[0],"value":25*sum(get(f"milestone:{p[0]}:{q}").get("status")=="مكتمل" for q in range(1,5))} for p in PROJECTS],"نسبة المعالم المكتملة لكل مبادرة","%",[p[0] for p in PROJECTS])
        st.subheader("محفظة التنفيذ المقترحة | 14 مبادرة و56 معلماً")
        timeline=[]
        for pr in PROJECTS:
            for q in range(1,5):
                v=get(f"milestone:{pr[0]}:{q}")
                state=v.get("status","لم يبدأ")
                end=datetime.date(2027,q*3,calendar.monthrange(2027,q*3)[1])
                if state!="مكتمل" and saudi_today()>end:state="متأخر"
                timeline.append({"label":pr[0],"period":f"Q{q}","state":state})
        ipc_matrix(timeline,"الجدول الزمني الربعي للمبادرات",["Q1","Q2","Q3","Q4"],[pr[0] for pr in PROJECTS])
        st.caption("معالم مقترحة حسب الربع؛ الحالة من سجل التنفيذ.")
        p=st.selectbox("المبادرة",PROJECTS,format_func=lambda p:p[0]+" | "+p[2])
        st.write(f"{p[1]} · {p[4]} · المالك: {p[3]} · يناير–ديسمبر 2027")
        st.info(f"مقياس داخلي مقترح (غير رسمي): {p[6]} — {p[7]}")
        st.write("الموارد: "+p[8])
        ipc_flow([(f"Q{q}",p[5][q-1]+" · "+get(f"milestone:{p[0]}:{q}").get("status","لم يبدأ")) for q in range(1,5)])
        for q in range(1,5):
            v=get(f"milestone:{p[0]}:{q}")
            due=datetime.date(2027,q*3,calendar.monthrange(2027,q*3)[1])
            with st.expander(f"Q{q} · {p[5][q-1]} | {v.get('status','لم يبدأ')}"):
                st.caption(f"موعد الاستحقاق المقترح: {due} · المسؤول: {p[3]}")
                with st.form(f"ipc27_ms_{p[0]}_{q}"):
                    options=["لم يبدأ","جارٍ","متعثر","مكتمل"]
                    state=st.selectbox("الحالة",options,index=options.index(v.get("status","لم يبدأ")),disabled=not editor)
                    evidence=st.text_input("مرجع دليل الإنجاز (رقم تقرير/مسار داخلي دون بيانات مرضى)",v.get("evidence",""),disabled=not editor)
                    note=st.text_area("ملاحظات / عائق",v.get("note",""),disabled=not editor)
                    if st.form_submit_button("حفظ المعلم",disabled=not editor,type="primary",use_container_width=True):
                        if state=="مكتمل" and not evidence.strip():st.error("دليل الإنجاز مطلوب")
                        else:save(f"milestone:{p[0]}:{q}",{"status":state,"evidence":evidence,"note":note})
    elif page=="المستهدفات":
        k=st.selectbox("المؤشر",KPIS,format_func=lambda k:f"{k[0]} | {k[4]}")
        x=get("kpi:"+str(k[0]))
        st.caption(f"{k[1]} · {k[2]} · {k[3]}")
        guidance,reference,caution=KPI_GUIDANCE[k[0]]
        with st.expander("تعريف المؤشر وطريقة القياس"):
            st.write(guidance)
            st.caption(reference)
            st.write(caution)
        y=cfg(k);b,n,fin,qs,printed,goal=PLAN_VALUES[k[0]]
        ipc_cards([("الأساس 2026",fmt(b),k[7],None),("الوطني",fmt(n),k[7],None),("مستهدف 2027",fmt(fin),k[7],None),("الهدف النصي",fmt(goal),k[7],None)])
        target_tabs=st.tabs(["المستهدفات","توثيق المؤشر","الجاهزية","المعيار المقارن","المحاكاة"])
        with target_tabs[0]:
            ipc_trend(trend_rows(k),"المستهدفات السنوية والربعية للمؤشر",y.get("unit","قيمة المؤشر"))
            ipc_cards([(f"Q{i}",fmt(v),"مستهدف الربع",None) for i,v in enumerate(qs,1)])
            if fin!=goal:st.warning("فرق بين جدول المستهدفات وشريحة الأهداف. متابعة الجدول تستخدم القيمة "+fmt(fin)+"، والهدف النصي يبقى "+fmt(goal)+". يلزم توثيق المراجعة قبل الرفع.")
            if k[0]==58:st.warning("خلية المحسوب في المصدر تظهر «0. 5»؛ لم تُفسر أو تُصحح تلقائياً.")
            if k[0]==63:st.warning("الحد الجدولي 0.60 أعلى من الحد النصي 0.595؛ بلوغ الجدول لا يثبت بلوغ الهدف النصي.")
            with st.expander("مراجعة حسابية للملف الرئيسي | جميع المؤشرات"):
                audit=[]
                for item in KPIS:
                    base,national,annual_t,quarters,cell,goal_t=PLAN_VALUES[item[0]]
                    expected=base+(100-base)*.15 if item[0]==52 else base*.85
                    audit.append({"المؤشر":item[0],"المحسوب في الملف (نص الخلية)":cell,"التغير من الأساس إلى الحد النصي":round(goal_t-base,4),"السنوي في الجدول":annual_t,"الحد النصي":goal_t,"فرق الجدول عن النص":round(annual_t-goal_t,4),"النتيجة بافتراض مرجع 100% أو صفر":round(expected,4),"المراجعة":"خلية ملتبسة؛ توثيق مطلوب" if item[0]==58 else "فرق دقة أو تقريب يحتاج مراجعة" if annual_t!=goal_t else "متطابق جدولياً ونصياً"})
                st.dataframe(audit,hide_index=True,use_container_width=True)
                st.caption("الافتراض الحسابي 100% لنظافة اليدين وصفر لبقية المؤشرات يستنتج من صياغة الأهداف فقط، وليس قيمة مرجعية معتمدة من الشركة. لا يستبدل أي رقم من الملف. عمود المحسوب يبدو في معظم الصفوف مقدار التحسن لا المستهدف المحسوب؛ خلية 58 تحتاج تصحيحاً من صاحب الملف.")
            st.markdown("##### جدول المؤشرات السبعة")
            st.dataframe([{"المؤشر":k[4],"الأساس 2026":PLAN_VALUES[k[0]][0],"الوطني":PLAN_VALUES[k[0]][1],"مستهدف 2027":PLAN_VALUES[k[0]][2],"Q1":PLAN_VALUES[k[0]][3][0],"Q2":PLAN_VALUES[k[0]][3][1],"Q3":PLAN_VALUES[k[0]][3][2],"Q4":PLAN_VALUES[k[0]][3][3]} for k in KPIS],hide_index=True,use_container_width=True)
            with st.expander("ملاحظات التوثيق والمراجعة الحسابية"):
                st.write("الأساس من الملف؛ يلزم التحقق من إقفال 2026 قبل الرفع. القيم المرجعية غير واردة صراحة. توجد فروق بين الأهداف النصية والجدول، خاصة 63 وخلية المحسوب 58.")
        with target_tabs[1]:
            if not editor:st.caption("توثيق البطاقة من صلاحيات رئيس القسم.")
            with st.form("ipc27_kpi_"+str(k[0])):
                r=st.text_input("القيمة المرجعية المعتمدة من الشركة (غير واردة صراحة)",str(x.get("r") if x.get("r") is not None else ""),disabled=not editor)
                unit=st.text_input("وحدة بطاقة المؤشر",x.get("unit",k[7]),disabled=not editor)
                modes=["ratio","count","direct"]
                mode=st.selectbox("طريقة التجميع حسب البطاقة",modes,index=modes.index(x.get("mode",k[8])),format_func=lambda m:{"ratio":"بسط/مقام","count":"مجموع أعداد","direct":"نتيجة مستقلة لكل فترة"}[m],disabled=not editor)
                factor=st.number_input("معامل المعدل حسب البطاقة",min_value=1,value=int(x.get("factor",k[9])),disabled=not editor)
                card=st.text_input("مرجع البطاقة والإصدار ونطاق المنشآت والفئة",x.get("card",""),disabled=not editor)
                baseline_source=st.text_input("مرجع نتيجة 2026 النهائية",x.get("baseline_source",""),disabled=not editor)
                baseline_complete=st.checkbox("تحققت من إقفال 2026 ومطابقة القيمة والنطاق",bool(x.get("baseline_complete") and x.get("plan_version")==PLAN_VERSION),disabled=not editor)
                national_source=st.text_input("مرجع المستهدف الوطني والتحقق من مطابقته للملف",x.get("national_source",""),disabled=not editor)
                reference_source=st.text_input("مرجع القيمة المرجعية المعتمدة من الشركة",x.get("reference_source",""),disabled=not editor)
                reconciliation=st.text_area("مرجع مراجعة المحسوب والفرق بين الجدول والهدف النصي وتأكيد المستهدف النهائي",x.get("reconciliation",""),disabled=not editor)
                verified=st.checkbox("تحققت من بطاقة المؤشر ووحدته واتجاهه ونطاقه وفق الملف الجديد",bool(y.get("measurement_verified")),disabled=not editor)
                if st.form_submit_button("حفظ توثيق المؤشر",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        R=parse_num(r)
                        if verified and (not card.strip() or not unit.strip() or "تحدد" in unit):raise ValueError("أكمل مرجع البطاقة والوحدة والنطاق")
                        if baseline_complete and (saudi_today()<datetime.date(2027,1,1) or not baseline_source.strip()):raise ValueError("إقفال 2026 بعد اكتمال السنة مع توثيق المصدر")
                        if R is not None and not reference_source.strip():raise ValueError("وثّق القيمة المرجعية")
                        if R is not None and ((k[6]=="up" and R<b) or (k[6]=="down" and R>b)):raise ValueError("راجع اتجاه القيمة المرجعية")
                        if verified and mode=="count" and k[0]!=62:raise ValueError("المستهدفات في الملف لهذا المؤشر معدلات أو نسب، وليست مجموع أعداد؛ راجع البطاقة")
                        if verified and k[0]==52 and (mode=="count" or (mode=="ratio" and factor!=100)):raise ValueError("نظافة اليدين: نسبة مئوية بمعامل 100 عند التجميع")
                        if verified and k[0] in (58,59,60) and (mode=="count" or (mode=="ratio" and factor!=1000)):raise ValueError("معدل العدوى: معامل 1000 عند التجميع بحسب دليل الترصد")
                        if get("approval").get("decision"):raise ValueError("ألغِ تسجيل الاعتماد أولاً قبل تغيير التوثيق")
                        if any(key.startswith(("month:"+str(k[0])+":","direct:"+str(k[0])+":")) for key in records) and (mode!=x.get("mode",k[8]) or factor!=x.get("factor",k[9]) or unit!=x.get("unit",k[7]) or k[6]!=x.get("direction",k[6])):raise ValueError("توجد قياسات سابقة؛ تغيير وحدة أو طريقة القياس يحتاج مراجعة تقنية")
                        save("kpi:"+str(k[0]),{"b":b,"n":n,"r":R,"fallback":False,"unit":unit,"mode":mode,"factor":factor,"card":card,"verified":verified,"direction":k[6],"baseline_source":baseline_source,"baseline_complete":baseline_complete,"national_source":national_source,"reference_source":reference_source,"reconciliation":reconciliation,"plan_version":PLAN_VERSION})
                    except ValueError as e:st.error(str(e))
            if y.get("r") is not None and y.get("reference_source"):
                calc,calculated_final=target(b,n,y["r"],k[6])
                st.caption("إعادة حساب للمراجعة فقط، لا تستبدل جدول المصدر: "+fmt(calculated_final))
            st.subheader("تجهيز خط أساس 2026 | مسودة مستقلة")
            prepkey="prep26:"+str(k[0])
            prep=get(prepkey)
            with st.expander("تجميع البسط والمقام لعام 2026"):
                st.caption("للمعدلات: كل سطر شهر,بسط,مقام (مثال افتراضي 1,4,2500). للأعداد: شهر,عدد. لا تستخدمها للنتائج اللحظية. أدخل بيانات مجمعة فقط.")
                with st.form("ipc27_prep_"+str(k[0])):
                    pm=st.selectbox("نوع التجميع المؤقت",["ratio","count"],index=0 if prep.get("mode","ratio")=="ratio" else 1,disabled=not editor)
                    pf=st.number_input("معامل المعدل",min_value=1,value=int(prep.get("factor",100 if k[0]==52 else 1000)),disabled=not editor)
                    pt=st.text_area("بيانات الأشهر CSV بدون رأس",prep.get("text",""),height=150,disabled=not editor)
                    ps=st.text_input("مصدر البيانات ونطاقها",prep.get("source",""),disabled=not editor)
                    if st.form_submit_button("حفظ مسودة بيانات 2026",disabled=not editor,type="primary",use_container_width=True):
                        try:
                            seen=set()
                            for line in pt.splitlines():
                                if not line.strip():continue
                                parts=[v.strip() for v in line.split(",")]
                                if len(parts)!=(3 if pm=="ratio" else 2):raise ValueError("تحقق من عدد الحقول")
                                m=int(parts[0]);num=parse_num(parts[1]);den=parse_num(parts[2]) if pm=="ratio" else None
                                if m not in range(1,13) or m in seen:raise ValueError("الشهر بين 1 و12 ولا يتكرر")
                                if num is None or num%1 or (pm=="ratio" and (den is None or den%1 or (den==0 and num>0))):raise ValueError("تحقق من البسط والمقام")
                                if k[0]==52 and (pm!="ratio" or pf!=100 or num>den):raise ValueError("نظافة اليدين: معامل 100 والبسط لا يتجاوز المقام")
                                seen.add(m)
                            if seen and not ps.strip():raise ValueError("مرجع البيانات مطلوب")
                            save(prepkey,{"mode":pm,"factor":pf,"text":pt,"source":ps})
                        except ValueError as e:st.error(str(e))
                if prep.get("text"):
                    parsed=[[v.strip() for v in line.split(",")] for line in prep["text"].splitlines() if line.strip()]
                    total=sum(float(v[1]) for v in parsed)
                    den=sum(float(v[2]) for v in parsed) if prep["mode"]=="ratio" else None
                    provisional=(total/den*prep["factor"] if den else None) if prep["mode"]=="ratio" else total
                    c=st.columns(3)
                    c[0].metric("أشهر مدخلة",f"{len(parsed)}/12")
                    c[1].metric("مجموع البسط",fmt(total))
                    c[2].metric("النتيجة المؤقتة",fmt(provisional))
                    st.caption("مسودة فقط؛ لا تنقل إلى الأساس قبل انتهاء السنة والتحقق من كامل الفترة ونطاق البطاقة. لا نحسب متوسط الأشهر.")
        with target_tabs[2]:
            st.subheader("مصفوفة جاهزية مستهدفات 2027")
            matrix=[]
            for item in KPIS:
                c=cfg(item)
                missing=[]
                if not c.get("measurement_verified"):missing.append("بطاقة القياس")
                if not c.get("baseline_complete") or not c.get("baseline_source") or saudi_today()<datetime.date(2027,1,1):missing.append("إقفال الأساس 2026")
                if not c.get("national_source"):missing.append("توثيق الوطني")
                if c.get("r") is None or not c.get("reference_source"):missing.append("القيمة المرجعية")
                if not c.get("reconciliation"):missing.append("مراجعة المحسوب والمستهدف")
                matrix.append({"رقم":item[0],"المؤشر":item[4],"خط الأساس في الملف":c["b"],"الوطني في الملف":c["n"],"السنوي في الجدول":c["plan_t"],"الهدف النصي":c["plan_goal"],"الجاهزية":"جاهز للمراجعة" if ready_for_approval(item) else "، ".join(missing) or "تحتاج مراجعة"})
            ipc_matrix([{"label":str(item[0])+" · "+item[4],"period":"البطاقة","state":"مستوفى" if cfg(item).get("measurement_verified") else "يحتاج استكمال"} for item in KPIS]+[{"label":str(item[0])+" · "+item[4],"period":"إقفال الأساس","state":"مستوفى" if cfg(item).get("baseline_complete") and cfg(item).get("baseline_source") and saudi_today()>=datetime.date(2027,1,1) else "يحتاج استكمال"} for item in KPIS]+[{"label":str(item[0])+" · "+item[4],"period":"جاهزية الرفع","state":"مستوفى" if ready_for_approval(item) else "يحتاج استكمال"} for item in KPIS],"جاهزية توثيق المؤشرات",["البطاقة","إقفال الأساس","جاهزية الرفع"])
            st.dataframe(matrix,hide_index=True,use_container_width=True)
            st.download_button("تنزيل مصفوفة الجاهزية CSV",csv_bytes(matrix),"IPC2027-target-readiness.csv","text/csv")
        with target_tabs[3]:
            st.subheader("المعيار المقارن | التجمعات المماثلة")
            st.caption("ملحق 6 من المنهجية، ص12 من الملف: نتائج 2026 للتجمعات المماثلة تقسم إلى أربع شرائح؛ حدودها ثابتة طوال سنة التقييم. المعيار للمقارنة والتحفيز وليس لحساب المستهدف.")
            peerkey="peer:"+str(k[0]);peer=get(peerkey)
            with st.form("ipc27_"+peerkey):
                cohort=st.text_input("مجموعة التجمعات المماثلة المعتمدة",peer.get("cohort",""),disabled=not editor)
                peer_source=st.text_input("مصدر حدود الشرائح لنتائج 2026",peer.get("source",""),disabled=not editor)
                fields=st.columns(3)
                p12=fields[0].text_input("حد الشريحة 1 / 2",str(peer.get("p12","")),disabled=not editor)
                p23=fields[1].text_input("حد الشريحة 2 / 3",str(peer.get("p23","")),disabled=not editor)
                p34=fields[2].text_input("حد الشريحة 3 / 4",str(peer.get("p34","")),disabled=not editor)
                if st.form_submit_button("تثبيت حدود المعيار المقارن",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        a,b,c=map(parse_num,(p12,p23,p34))
                        if None in (a,b,c) or not cohort.strip() or not peer_source.strip() or not cfg(k):raise ValueError("يلزم تعريف مؤشر موثق ومجموعة ومصدر وحدود الشرائح")
                        d=direction(k)
                        if d=="up" and not a>=b>=c or d=="down" and not a<=b<=c or d not in ("up","down"):raise ValueError("ترتيب الحدود يجب أن يوافق اتجاه المؤشر؛ الشريحة 1 الأفضل")
                        if peer and saudi_today()>=datetime.date(2027,1,1) and (a,b,c)!=(peer.get("p12"),peer.get("p23"),peer.get("p34")):raise ValueError("حدود المقارنة ثابتة خلال 2027")
                        save(peerkey,{"cohort":cohort,"source":peer_source,"p12":a,"p23":b,"p34":c,"direction":d})
                    except ValueError as e:st.error(str(e))
            if peer:
                val=cfg(k).get("b");threshold=peer.get("p12");d=direction(k)
                if val is not None and threshold is not None and d==peer.get("direction"):
                    c=st.columns(3)
                    c[0].metric("خط أساس التجمع",fmt(val))
                    c[1].metric("بداية الشريحة الأفضل",fmt(threshold))
                    c[2].metric("المسافة نحو الشريحة الأفضل",fmt(max(0,threshold-val) if d=="up" else max(0,val-threshold)))
                st.caption("لا يُستنتج ترتيب رسمي دون اعتماد طريقة التعامل مع القيم المتساوية وحدود الشرائح.")
        with target_tabs[4]:
            st.subheader("محاكي السيناريوهات | لا يغير المستهدف الرسمي")
            st.caption("قيم افتراضية للتخطيط فقط وليست قيماً وطنية معتمدة.")
            sd=st.radio("اتجاه المحاكاة",["up","down"],format_func=lambda d:"الأعلى أفضل" if d=="up" else "الأقل أفضل",horizontal=True,key="ipc27_simdir")
            c1,c2,c3=st.columns(3)
            sb=c1.number_input("أساس افتراضي",min_value=0.0,value=90.0 if sd=="up" else 2.0,step=0.1,key="ipc27_simb_"+sd)
            sn=c2.number_input("وطني افتراضي",min_value=0.0,value=85.0 if sd=="up" else 1.8,step=0.1,key="ipc27_simn_"+sd)
            sr=c3.number_input("مرجع افتراضي",min_value=0.0,value=100.0 if sd=="up" else 0.0,step=0.1,key="ipc27_simr_"+sd)
            if (sd=="up" and sr<sb) or (sd=="down" and sr>sb):st.error("راجع اتجاه القيمة المرجعية")
            else:
                sc,sf=target(sb,sn,sr,sd)
                c=st.columns(3);c[0].metric("المحسوب",fmt(sc));c[1].metric("النهائي المقترح",fmt(sf));c[2].metric("التحسن المطلوب",fmt(abs(sf-sb)))
                sim_q=qtargets({"b":sb,"n":sn,"r":sr},sd)
                ipc_trend([{"period":"2026","series":"الأساس الافتراضي","value":sb}]+[{"period":f"Q{i}","series":label,"value":v} for i,t in enumerate(sim_q,1) for label,v in (("المستهدف الافتراضي",t),("الوطني الافتراضي",sn))],"مسار المحاكاة فقط","قيمة افتراضية")
                st.dataframe([{"الربع":i,"مستهدف افتراضي":fmt(v)} for i,v in enumerate(sim_q,1)],hide_index=True,use_container_width=True)
    elif page=="الرصد والأداء":
        k=st.selectbox("المؤشر",KPIS,format_func=lambda k:f"{k[0]} | {k[4]}",key="ipc27_measurek")
        x=cfg(k);mode=x.get("mode",k[8])
        if not x.get("measurement_verified"):
            st.info("مستهدفات الخطة متاحة الآن؛ إدخال النتائج يتطلب توثيق بطاقة المؤشر في المؤشرات والمستهدفات.")
            ipc_trend(trend_rows(k),"المسار المستهدف من الملف؛ القياس ينتظر توثيق البطاقة",x.get("unit","قيمة المؤشر"))
            st.dataframe([{"الربع":f"Q{i}","المستهدف":t} for i,t in enumerate(qtargets(x,direction(k)),1)],hide_index=True,use_container_width=True)
            return
        measure_tabs=st.tabs(["الأداء","إدخال القياس","التحقق من البيانات"])
        direct=mode=="direct"
        with measure_tabs[1]:
            period=st.selectbox("الفترة",list(range(1,13))+["Q1","Q2","Q3","Q4","Y"] if direct else list(range(1,13)),format_func=lambda m: str(m)+"/2027" if isinstance(m,int) else str(m),key="ipc27_period")
            key=(f"direct:{k[0]}:{period}" if direct else f"month:{k[0]}:{period}")
            v=get(key)
            if not editor:st.caption("إدخال النتائج الرسمية من صلاحيات رئيس القسم.")
            with st.form("ipc27_measure_"+key):
                n=st.text_input("النتيجة المعتمدة" if direct else "البسط / العدد المجمع",str(v.get("a" if direct else "n","")),disabled=not editor)
                d=st.text_input("المقام المجمع",str(v.get("d","")),disabled=not editor) if mode=="ratio" else ""
                source=st.text_input("مرجع التقرير المجمع والتحقق من النطاق",v.get("source",""),disabled=not editor)
                if st.form_submit_button("حفظ القياس",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        N,D=parse_num(n),parse_num(d)
                        if N is None or not source.strip() or (mode=="ratio" and D is None):raise ValueError("النتيجة ومرجعها والمقام عند انطباقه مطلوبة")
                        if mode=="ratio" and D==0 and N>0:raise ValueError("بسط موجب مع مقام صفر؛ راجع البيانات")
                        if k[0]==52 and ((mode=="ratio" and N>D) or (direct and N>100)):raise ValueError("تحقق من نسبة الالتزام")
                        if mode in ("ratio","count") and (N%1 or (D is not None and D%1)):raise ValueError("أدخل أعداداً صحيحة للبسط والمقام")
                        end_month=period if isinstance(period,int) else 12 if period=="Y" else int(period[1])*3
                        if saudi_today()<=datetime.date(2027,end_month,calendar.monthrange(2027,end_month)[1]):raise ValueError("لا تسجل نتيجة نهائية لفترة لم تكتمل بعد")
                        save(key,{"a":N,"source":source} if direct else {"n":N,"d":D,"source":source})
                    except ValueError as e:st.error(str(e))
        with measure_tabs[2]:
            st.subheader("التحقق من جودة بيانات الترصد")
            st.caption("دليل وقاية 2026، ص225: اكتمال ودقة وتوقيت البيانات، وعدالة المقارنة، واكتشاف أوجه الضعف. سجّل نتيجة التحقق المستقلة لا مجرد إدخال المعدل.")
            validation_period=st.selectbox("ربع التحقق",[1,2,3,4],key="ipc27_validation_q")
            vk=f"validation:{k[0]}:{validation_period}";vv=get(vk)
            with st.form("ipc27_"+vk):
                complete=st.checkbox("تحققت من اكتمال البسط والمقام والنطاق",vv.get("complete",False),disabled=not editor)
                accurate=st.checkbox("تحققت من تعريف الحالة ودقة التصنيف",vv.get("accurate",False),disabled=not editor)
                timely=st.checkbox("تحققت من التوقيت ودورية البطاقة",vv.get("timely",False),disabled=not editor)
                evidence=st.text_input("مرجع التحقق المجمع",vv.get("evidence",""),disabled=not editor)
                correction=st.text_area("الفجوات أو الإجراء التصحيحي",vv.get("correction",""),disabled=not editor)
                if st.form_submit_button("حفظ تحقق جودة البيانات",disabled=not editor,type="primary",use_container_width=True):
                    if not evidence.strip() or (not all((complete,accurate,timely)) and not correction.strip()):st.error("مرجع التحقق مطلوب وبيان معالجة الفجوات عند وجودها")
                    else:save(vk,{"complete":complete,"accurate":accurate,"timely":timely,"evidence":evidence,"correction":correction})
            if all(vv.get(z) for z in ("complete","accurate","timely","evidence")):st.success("تم توثيق التحقق لهذا الربع")
            else:st.caption("التحقق من جودة البيانات غير مكتمل لهذا الربع؛ لا تعتبر النتيجة تدقيقاً مستقلاً.")
        with measure_tabs[0]:
            data=[]
            for q in range(1,5):
                a=quarter(k,q);t=qtargets(x,direction(k))[q-1];n=x.get("n")
                compliance="يلزم حد الفترة" if not comparable_period(k) else "غير منطبق" if "QFR" not in k[2] and "SOF" not in k[2] else ("—" if None in (a,n) else ("ملتزم" if (a>=n if direction(k)=="up" else a<=n) else "غير ملتزم"))
                data.append({"الفترة":f"Q{q}","المستهدف":t,"النتيجة":a,"التحقيق %":achieved(x.get("b"),t,a,direction(k)),"الالتزام الوطني":compliance})
            st.dataframe(data,hide_index=True,use_container_width=True)
            ipc_trend(trend_rows(k),"الأداء الربعي مقابل المسار المستهدف",x.get("unit","قيمة المؤشر"))
            ipc_trend([{"period":str(m),"series":"النتيجة","value":result(k,[m],str(m))} for m in range(1,13)],"الاتجاه الشهري للنتائج الموثقة",x.get("unit","قيمة المؤشر"),[str(m) for m in range(1,13)])
            ipc_bars([{"label":row["الفترة"],"value":row["التحقيق %"]} for row in data],"تحقيق المستهدف الربعي","%",["Q1","Q2","Q3","Q4"])
            annual_actual=annual(k);annual_target=final(k)
            c=st.columns(3)
            c[0].metric("نتيجة السنة الكاملة",fmt(annual_actual))
            c[1].metric("المستهدف السنوي",fmt(annual_target))
            c[2].metric("تحقيق السنة %",fmt(achieved(x.get("b"),annual_target,annual_actual,direction(k))))
            if annual_actual is not None:
                text_goal=x["plan_goal"]
                st.write("بلوغ الحد النصي للهدف: "+("محقق" if (annual_actual>=text_goal if direction(k)=="up" else annual_actual<=text_goal) else "غير محقق")+" | الحد: "+fmt(text_goal))
            if ("QFR" in k[2] or "SOF" in k[2]) and annual_actual is not None and x.get("n") is not None:
                st.write("الالتزام الوطني السنوي: "+("ملتزم" if (annual_actual>=x["n"] if direction(k)=="up" else annual_actual<=x["n"]) else "غير ملتزم"))
            st.caption("المقارنة تستخدم الأرقام الجدولية من الملف الرئيسي؛ لا تعتبر بلوغ الجدول إثباتاً لبلوغ الحد النصي عند اختلافهما.")
            st.caption("المعدلات تجمع البسط والمقام، لا متوسط النتائج الشهرية. لا تعرض نتيجة الربع أو السنة دون اكتمال الأشهر؛ النتيجة المباشرة تحتاج إدخال كل فترة على حدة. قاعدة تساوي الأساس والمستهدف (100 عند بلوغه وإلا 0) مقترحة للمراجعة.")
    elif page=="المقارنات الوطنية":
        st.subheader("National KSA Benchmark | Waqaya 2025")
        ipc_cards([("المقارنات المرجعية","15","خمسة مجالات",None),("العناية المركزة","8","Adult / NICU / PICU",None),("العمليات الجراحية","6","SSI",None),("الغسيل الكلوي","1","DE Rate",None)])
        st.caption("القيم كما أرسلها القسم؛ نسخة التقرير السنوي الأصلية لم تتحقق بعد. وحدات الحساب وفق دليل الترصد 2026 وتحتاج مطابقة جداول التقرير.")
        group=st.radio("مجال الترصد",list(dict.fromkeys(r[1] for r in WAQAYA_2025)),horizontal=True,key="ipc27_waq_group")
        items=[r for r in WAQAYA_2025 if r[1]==group]
        # Show categories and units separately; no combined ranking of unlike infections.
        html='<div class="ipc-kpi-grid">'
        for bid,g,name,value,unit,factor,link in items:
            html+='<div class="ipc-kpi"><div class="code">'+escape(g)+'</div><div class="name">'+escape(name)+'</div><div class="number" style="font-size:30px;font-weight:800;color:#137c80;direction:ltr;text-align:right">'+f"{value:.2f}"+'</div><div class="meta">لكل '+escape(unit)+'</div></div>'
        st.markdown(html+'</div>',unsafe_allow_html=True)
        item=st.selectbox("اختر المؤشر للتحليل",items,format_func=lambda r:r[2],key="ipc27_waq_item")
        bid,g,name,benchmark,unit,factor,link=item
        if link is not None:
            pk=next(k for k in KPIS if k[0]==link)
            x=cfg(pk)
            ipc_cards([("مرجع 2025",fmt(benchmark),g,None),("خط أساس 2026",fmt(x["b"]),"ملف الخطة",None),("الوطني 2027",fmt(x["n"]),"ملف الخطة",None),("مستهدف 2027",fmt(final(pk)),"ملف الخطة",None)])
            ipc_trend([{"period":"2025","series":"مرجع وقاية","value":benchmark},{"period":"2026","series":"المستهدف","value":x["b"]}]+[{"period":f"Q{q}","series":"المستهدف","value":v} for q,v in enumerate(x["plan_q"],1)],"المرجع ومسار الخطة",unit,["2025","2026","Q1","Q2","Q3","Q4"])
            st.caption("ربط رقمي بالمؤشر "+str(link)+"؛ المقارنة المباشرة مشروطة بتطابق نطاق الترصد.")
        elif bid=="A-VAE":
            st.caption("VAE لا يساوي PVAP؛ يبقى مستهدف المؤشر 61 في ملف الخطة دون تغيير.")
        st.subheader("حاسبة المعدلات والمقارنة")
        st.caption("أداة حساب فورية متاحة للجميع؛ لا تحفظ البيانات ولا تدخل في نتيجة الخطة الرسمية.")
        cols=st.columns(2)
        events=cols[0].number_input("عدد الحالات أو الأحداث",min_value=0,step=1,key="ipc27_waq_n_"+bid)
        exposure=cols[1].number_input("المقام: "+unit.split(" ",1)[1],min_value=0,step=1,key="ipc27_waq_d_"+bid)
        same=st.checkbox("نفس تعريف الحالة ونطاق الترصد والمقام، مع مراعاة فئة الوزن / نوع العملية / الخطورة عند الانطباق",key="ipc27_waq_scope_"+bid)
        result_value=events/exposure*factor if exposure>0 else None
        if result_value is not None and same:
            delta=result_value-benchmark
            ipc_cards([("المعدل المحسوب",fmt(result_value),"لكل "+unit,None),("المرجع الوطني",fmt(benchmark),"2025 · القيمة المرسلة",None),("الفرق عن المرجع",fmt(delta),"المعدل − المرجع",None),("نسبة المعدل إلى المرجع",fmt(result_value/benchmark)+"×","مقارنة وصفية",None)])
            ipc_bars([{"label":"المعدل المحسوب","value":result_value},{"label":"مرجع وقاية 2025","value":benchmark}],"مقارنة المعدل بالمرجع","لكل "+unit,["المعدل المحسوب","مرجع وقاية 2025"])
            st.caption("المعدل "+("أعلى من" if delta>1e-10 else "أقل من" if delta< -1e-10 else "مساوٍ لـ")+" المرجع المرسل؛ المقارنة الوصفية ليست حكماً تنظيمياً ولا مقارنة معدلة للخطورة.")
        elif result_value is not None:
            st.metric("المعدل المحسوب",fmt(result_value))
            st.caption("أكد تطابق نطاق القياس قبل المقارنة.")
        else:st.caption("أدخل مقاماً أكبر من صفر.")
        with st.expander("المكتبة المرجعية كاملة",expanded=False):
            st.dataframe(waqaya_catalog(),hide_index=True,use_container_width=True)
        st.download_button("تنزيل المقارنات الوطنية CSV",csv_bytes(waqaya_catalog()),"Waqaya2025-KSA-Benchmarks.csv","text/csv",use_container_width=True)
    elif page=="البرنامج الوقائي":
        prevention_tabs=st.tabs(["تقييم المخاطر ICRA","التدريب والكفاءة","مؤشرات البرامج"])
        with prevention_tabs[0]:
            st.subheader("خطة IPC السنوية المبنية على المخاطر | ICRA")
            st.caption("تقييم مخاطر العدوى وتحديد الأولويات والتدخلات.")
            domains=[("ICRA-01","عدوى الأجهزة: CAUTI / CLABSI / PVAP","OO-02 / OO-03 / OO-04 / OO-05"),("ICRA-02","عدوى موضع الجراحة وإعادة معالجة الأدوات","OO-09"),("ICRA-03","MDRO والتفشيات والعزل","OO-06"),("ICRA-04","نظافة اليدين والاحتياطات القياسية","OO-01"),("ICRA-05","تنظيف وتطهير الأسطح في المنشآت الصحية، وتعقيم الأجهزة الطبية","OO-09"),("ICRA-06","تعرضات العاملين والوقاية التنفسية","OO-09"),("ICRA-07","جودة الترصد والبيانات","OO-08")]
            st.caption("المجالات المقترحة قابلة للتقييم حسب نطاق الخدمة. لا توجد درجات خطر فعلية مدخلة مسبقاً. مقياس 1–5 لكل عامل، والدرجة = الاحتمال × الأثر × ضعف الاستعداد (1 = استعداد مرتفع، 5 = ضعف مرتفع)؛ هذا السلم تصميم داخلي يحتاج اعتماد أداة ICRA.")
            domain=st.selectbox("مجال تقييم الخطر",domains,format_func=lambda v:v[0]+" | "+v[1])
            v=get("icra:"+domain[0])
            with st.form("ipc27_icra_"+domain[0]):
                applicable=st.checkbox("ينطبق على نطاق خدمات القسم",v.get("applicable",True),disabled=not editor)
                source=st.text_area("أدلة مراجعة 2026 / سبب عدم الانطباق",v.get("source",""),disabled=not editor)
                p=st.slider("احتمال الحدوث",1,5,v.get("p",3),disabled=not editor)
                i=st.slider("الأثر على المرضى والعاملين والزوار",1,5,v.get("i",3),disabled=not editor)
                w=st.slider("ضعف الاستعداد",1,5,v.get("w",3),disabled=not editor)
                intervention=st.text_area("التدخل المقترح والهدف القابل للقياس",v.get("intervention",""),disabled=not editor)
                owner=st.text_input("المسؤول",v.get("owner",""),disabled=not editor)
                due=st.text_input("الإطار الزمني أو موعد الاستحقاق",v.get("due",""),disabled=not editor)
                eval_method=st.text_area("طريقة تقييم الأثر ودوريته",v.get("eval",""),disabled=not editor)
                if st.form_submit_button("حفظ تقييم ICRA",disabled=not editor,type="primary",use_container_width=True):
                    if not source.strip() or (applicable and not all(z.strip() for z in (intervention,owner,due,eval_method))):st.error("أكمل دليل المراجعة، والتدخل والمالك والمدة والتقييم عند الانطباق")
                    else:save("icra:"+domain[0],{"applicable":applicable,"source":source,"p":p,"i":i,"w":w,"intervention":intervention,"owner":owner,"due":due,"eval":eval_method})
            icra=[]
            for rid,title,goal in domains:
                v=get("icra:"+rid);score=v["p"]*v["i"]*v["w"] if v.get("applicable") and all(z in v for z in ("p","i","w")) else None
                icra.append({"الرمز":rid,"المجال":title,"الارتباط":goal,"الدرجة":score,"الحالة":"مقيّم" if score is not None else "غير منطبق" if v and not v.get("applicable") else "لم يقيّم","مصدر المراجعة":v.get("source",""),"التدخل":v.get("intervention",""),"المالك":v.get("owner",""),"الموعد":v.get("due",""),"طريقة التقييم":v.get("eval","")})
            icra.sort(key=lambda v:v["الدرجة"] if v["الدرجة"] is not None else -1,reverse=True)
            ipc_bars([{"label":row["الرمز"],"value":row["الدرجة"]} for row in icra],"ترتيب أولويات ICRA بعد التقييم","درجة الخطر (من 125)")
            st.dataframe(icra,hide_index=True,use_container_width=True)
            st.download_button("تنزيل تقييم المخاطر السنوي ICRA",csv_bytes(icra),"IPC2027-ICRA.csv","text/csv")
        with prevention_tabs[1]:
            st.subheader("خطة التدريب المبنية على الاحتياج والكفاءة")
            programs=[("TR-01","BICSL / الاحتياطات الأساسية"),("TR-02","نظافة اليدين وتوحيد المراقبين"),("TR-03","حزم القسطرة البولية والخط المركزي"),("TR-04","PVAP والعناية التنفسية"),("TR-05","التفشيات والعزل وMDRO"),("TR-06","إعادة معالجة الأجهزة الطبية (CSSD) وتنظيف وتطهير الأسطح في المنشآت الصحية"),("TR-07","صحة العاملين والتعرضات"),("TR-08","ترصد HAI والتحقق من البيانات")]
            prog=st.selectbox("المسار التدريبي المقترح",programs,format_func=lambda v:v[0]+" | "+v[1])
            q=st.selectbox("ربع التدريب",[1,2,3,4],key="ipc27_training_q")
            key=f"training:{prog[0]}:{q}";v=get(key)
            with st.form("ipc27_"+key):
                need=st.text_area("الاحتياج ومصدره (تقييم / تدقيق / اتجاه عدوى)",v.get("need",""),disabled=not editor)
                audience=st.text_input("الفئة المستهدفة",v.get("audience",""),disabled=not editor)
                planned=st.text_input("عدد المستهدفين",str(v.get("planned","")),disabled=not editor)
                trained=st.text_input("عدد من أتموا التدريب",str(v.get("trained") if v.get("trained") is not None else ""),disabled=not editor)
                assessed=st.text_input("عدد من تم تقييم كفاءتهم",str(v.get("assessed") if v.get("assessed") is not None else ""),disabled=not editor)
                passed=st.text_input("عدد من اجتازوا تقييم الكفاءة",str(v.get("passed") if v.get("passed") is not None else ""),disabled=not editor)
                method=st.text_input("طريقة التقييم النظري/العملي والمالك",v.get("method",""),disabled=not editor)
                evidence=st.text_input("مرجع الدليل المجمع دون أسماء",v.get("evidence",""),disabled=not editor)
                if st.form_submit_button("حفظ التدريب",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        P,T,A,C=map(parse_num,(planned,trained,assessed,passed))
                        if P is None or P<=0 or any(z is not None and z%1 for z in (P,T,A,C)):raise ValueError("أدخل أعداداً صحيحة ومستهدفاً موجباً")
                        if not all(z.strip() for z in (need,audience,method)):raise ValueError("وثّق الاحتياج والفئة وطريقة التقييم والمالك")
                        if (A is not None and (T is None or A>T)) or (C is not None and (A is None or C>A)):raise ValueError("المدربون ≥ المقيمون ≥ المجتازون؛ يجوز تجاوز عدد المستهدفين")
                        if any(z is not None for z in (T,A,C)) and not evidence.strip():raise ValueError("مرجع الإنجاز مطلوب")
                        save(key,{"need":need,"audience":audience,"planned":P,"trained":T,"assessed":A,"passed":C,"method":method,"evidence":evidence})
                    except ValueError as e:st.error(str(e))
            training=[]
            for pid,title in programs:
                for j in range(1,5):
                    x=get(f"training:{pid}:{j}");p=x.get("planned");t=x.get("trained");a=x.get("assessed");c=x.get("passed")
                    training.append({"البرنامج":title,"الربع":j,"المستهدفون":p,"المدربون":t,"المقيمون":a,"المجتازون":c,"تغطية التدريب %":100*t/p if p and t is not None else None,"اجتياز الكفاءة %":100*c/a if a and c is not None else None,"الفئة":x.get("audience",""),"الاحتياج":x.get("need",""),"التقييم والمالك":x.get("method",""),"الدليل":x.get("evidence","")})
            ipc_bars([{"label":label,"value":get(f"training:{prog[0]}:{q}").get(field)} for label,field in [("المستهدفون","planned"),("المدربون","trained"),("المقيمون","assessed"),("المجتازون","passed")]],"مراحل التدريب والكفاءة للمسار والربع المختارين","عدد المشاركين",["المستهدفون","المدربون","المقيمون","المجتازون"])
            ipc_trend([{"period":f"Q{r['الربع']}","series":metric,"value":r[metric]} for r in training if r["البرنامج"]==prog[1] for metric in ("تغطية التدريب %","اجتياز الكفاءة %")],"التغطية والكفاءة عبر الأرباع","%",["Q1","Q2","Q3","Q4"])
            st.dataframe(training,hide_index=True,use_container_width=True)
            st.download_button("تنزيل الخطة التدريبية ومؤشرات الكفاءة",csv_bytes(training),"IPC2027-training.csv","text/csv")
            st.caption("إتمام التدريب لا يساوي الحصول على رخصة BICSL؛ يُحسب مؤشر الرخصة من الأعداد المعتمدة في المصدر الرسمي، ولا تضاف هذه المقاييس إلى نموذج رفع المؤشرات السبعة.")
        with prevention_tabs[2]:
            st.subheader("متابعة البرامج الوقائية | مؤشرات مساندة مستقلة")
            st.caption("مؤشرات مساندة للمتابعة الداخلية، خارج مؤشرات الرفع السبعة.")
            support=[("S-01","الكشف والإبلاغ عن التفشيات في المدة المحددة","البلاغات في المدة المحددة","إجمالي بلاغات التفشيات","GDIPC Platform"),("S-02","احتواء التفشيات","تفشيات C المحتواة","إجمالي التفشيات","GDIPC Platform"),("S-03","الالتزام بمعايير مكافحة العدوى ICA","نسبة معتمدة مباشرة","", "GDIPC Platform"),("S-04","تغطية رخص BICSL","عدد الحاصلين على الرخصة","عدد العاملين المستهدفين","Hesn+")]
            item=st.selectbox("مؤشر البرنامج المساند",support,format_func=lambda z:z[0]+" · "+z[1])
            q=st.selectbox("فترة المتابعة",[1,2,3,4],key="ipc27_support_q")
            skey=f"support:{item[0]}:{q}";v=get(skey)
            with st.form("ipc27_"+skey):
                ns=st.text_input(item[2],str(v.get("n") if v.get("n") is not None else ""),disabled=not editor)
                ds=st.text_input(item[3],str(v.get("d") if v.get("d") is not None else ""),disabled=not editor) if item[3] else ""
                state=st.selectbox("حالة البيانات",["غير متوفرة","نتيجة موثقة","غير منطبق"],index=["غير متوفرة","نتيجة موثقة","غير منطبق"].index(v.get("state","غير متوفرة")),disabled=not editor)
                source=st.text_input("مرجع التحقق والنطاق – "+item[4],v.get("source",""),disabled=not editor)
                if st.form_submit_button("حفظ متابعة البرنامج",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        N,D=map(parse_num,(ns,ds))
                        if state!="غير متوفرة" and not source.strip():raise ValueError("مرجع التحقق أو سبب عدم الانطباق مطلوب")
                        if state=="نتيجة موثقة":
                            if N is None or (item[3] and (D is None or N%1 or D%1 or D==0)):raise ValueError("أدخل بسطاً ومقاماً صالحين؛ لا تحتسب النسبة بمقام صفر")
                            if item[0] in ("S-01","S-02") and N>D:raise ValueError("البسط لا يتجاوز المقام")
                            if item[0]=="S-03" and N>100:raise ValueError("نسبة ICA بين 0 و100")
                            if saudi_today()<=datetime.date(2027,q*3,calendar.monthrange(2027,q*3)[1]):raise ValueError("الفترة لم تكتمل بعد")
                        else:N=D=None
                        save(skey,{"n":N,"d":D,"state":state,"source":source})
                    except ValueError as e:st.error(str(e))
            supp_rows=[]
            for sid,title,num,den,src in support:
                for j in range(1,5):
                    v=get(f"support:{sid}:{j}");N=v.get("n");D=v.get("d")
                    value=(100*N/D if den and D else N if not den else None) if v.get("state")=="نتيجة موثقة" and N is not None else None
                    supp_rows.append({"المؤشر الداخلي":title,"الربع":j,"النتيجة %":value,"الحالة":v.get("state","غير متوفرة"),"المصدر":src,"مرجع التحقق":v.get("source","")})
            ipc_trend([{"period":f"Q{r['الربع']}","series":"النتيجة","value":r["النتيجة %"]} for r in supp_rows if r["المؤشر الداخلي"]==item[1]],"اتجاه مؤشر البرنامج المساند","%",["Q1","Q2","Q3","Q4"])
            st.dataframe(supp_rows,hide_index=True,use_container_width=True)
            st.download_button("تنزيل مؤشرات البرامج المساندة",csv_bytes(supp_rows),"IPC2027-support-programs.csv","text/csv")
            st.caption("صفر بلاغات لا يعني امتثالاً 100%؛ يُرجع إلى آلية التحقق المعتمدة، وكذلك عند اكتشاف تفشيات غير مبلغ عنها. مؤشرات GDIPC 2025 ليست بدائل عن بطاقة QFR-36.")
    elif page=="المخاطر والتصحيح":
        st.subheader("سجل المخاطر | احتمال × أثر")
        riskplot=[]
        for rid,project,title,prob,impact,mitigation,owner in RISKS:
            v=get("risk:"+rid)
            if v and not v.get("closed"):
                riskplot.append({"label":rid,"prob":v.get("prob",prob),"impact":v.get("impact",impact),"score":v.get("prob",prob)*v.get("impact",impact),"title":title})
        st.markdown("##### مصفوفة المخاطر 5 × 5")
        cells=[{"prob":p,"impact":i,"score":p*i,"level":"مرتفع" if p*i>=15 else "متوسط" if p*i>=8 else "منخفض","count":sum(r["prob"]==p and r["impact"]==i for r in riskplot)} for p in range(1,6) for i in range(1,6)]
        ipc_chart(cells,{"height":260,"encoding":{"x":{"field":"prob","type":"ordinal","title":"الاحتمالية","sort":[1,2,3,4,5]},"y":{"field":"impact","type":"ordinal","title":"الأثر","sort":[5,4,3,2,1]},"tooltip":[{"field":"score","title":"درجة الخطر"},{"field":"count","title":"عدد المخاطر المقيمة المفتوحة"}]},"layer":[{"mark":{"type":"rect","stroke":"white","strokeWidth":2},"encoding":{"color":{"field":"level","type":"nominal","title":None,"scale":{"domain":["منخفض","متوسط","مرتفع"],"range":["#d5eee3","#f8e5b8","#f2c9c9"]}}}},{"mark":{"type":"text","fontSize":14,"fontWeight":"bold","color":"#263b49"},"encoding":{"text":{"field":"count","type":"quantitative"}}}]})
        st.caption("الأرقام عدد المخاطر المفتوحة التي تم حفظ تقييمها؛ الألوان حدود التصنيف وفق نموذج الخطة. التقديرات الافتراضية غير المحفوظة لا تدخل في الرسم.")
        ipc_bars([{"label":r["label"],"value":r["score"]} for r in riskplot],"درجات المخاطر المفتوحة المقيمة","من 25")
        for rid,project,title,prob,impact,mitigation,owner in RISKS:
            v=get("risk:"+rid);score=v.get("prob",prob)*v.get("impact",impact)
            with st.expander(f"{rid} | {title} | {score}/25"):
                st.write(f"{project} · {owner} · المعالجة المقترحة: {mitigation}")
                with st.form("ipc27_"+rid):
                    a=st.slider("الاحتمال",1,5,v.get("prob",prob),disabled=not editor)
                    b=st.slider("الأثر",1,5,v.get("impact",impact),disabled=not editor)
                    closed=st.checkbox("مغلق بعد التحقق",v.get("closed",False),disabled=not editor)
                    ev=st.text_input("دليل المعالجة",v.get("evidence",""),disabled=not editor)
                    if st.form_submit_button("حفظ تقييم الخطر",disabled=not editor,type="primary",use_container_width=True):
                        if closed and not ev.strip():st.error("دليل الإغلاق مطلوب")
                        else:save("risk:"+rid,{"prob":a,"impact":b,"closed":closed,"evidence":ev})
        st.caption("تُدار الإجراءات التصحيحية ومتابعة التكلفة في صفحة الانحرافات والتكلفة، باستخدام نفس السجلات السابقة.")
    elif page=="الانحرافات والتكلفة":
        dev_tabs=st.tabs(["لوحة المتابعة","خطة التصحيح"] if editor else ["إضافة مقترح","لوحة المتابعة"])
        overview_tab=dev_tabs[0] if editor else dev_tabs[1]
        edit_tab=dev_tabs[1] if editor else dev_tabs[0]
        with overview_tab:
            st.subheader("الانحرافات والإجراءات التصحيحية")
            st.caption("متابعة التعثر والتكاليف الإضافية للتصحيح.")
            dev=deviation_rows()
            pending=[r for r in dev if r["استعادة الأداء"]!="متحقق بعد التحقق"]
            ipc_cards([("تحتاج متابعة",len(pending),"الحالات التي لم يثبت تعافيها",None),("إجراءات متأخرة",sum(r["متأخر"]=="نعم" for r in pending),"تجاوز موعد التنفيذ",None),("تعافٍ موثق",len(dev)-len(pending),"بعد التحقق من الأثر",None),("دون خطة",sum(not r["الإجراء"] for r in pending),"تحتاج إجراءً ومسؤولاً",None)])
            st.caption("لا تُصنف الفترة المستقبلية كفشل. غياب النتيجة بعد نهاية الفترة تنبيه للتحقق من الدورية، لا نتيجة صفرية. التنبيهات التاريخية تبقى في السجل بعد التعافي.")
            st.subheader("التكاليف الإضافية | ريال سعودي")
            finance=[]
            for label,field in [("التقديرية","التقديري الإضافي (ر.س)"),("المعتمدة","المعتمد الإضافي (ر.س)"),("الصرف الفعلي","الفعلي الإضافي (ر.س)")]:
                vals=[r[field] for r in dev if r[field] is not None]
                finance.append((label,fmt(sum(vals))+" ر.س" if vals else "—",f"موثق {len(vals)}/{len(dev)} حالة",None))
            over=[r["فرق التكلفة (فعلي − معتمد)"] for r in dev if r["فرق التكلفة (فعلي − معتمد)"] is not None and r["فرق التكلفة (فعلي − معتمد)"]>0]
            finance.append(("تجاوز الميزانية",fmt(sum(over))+" ر.س" if over else "—","التجاوزات المثبتة فقط",None))
            ipc_cards(finance)
            st.caption("الإجماليات تخص التكاليف الإضافية فقط ولا تضاف تلقائياً إلى ميزانية المبادرات. إذا كان التدخل ممولاً ضمن مبادرة قائمة سجّل مرجعها ولا تكرر المبلغ. الفراغ يعني غير محدد؛ الصفر يعني دون تكلفة إضافية موثقة.")
            with st.expander("آلية معالجة الانحراف"):
                ipc_flow([("رصد الانحراف","مستهدف / التزام / تراجع"),("تحليل السبب","RCA"),("الإجراء","المالك والموعد"),("الموارد","التقدير والاعتماد والصرف"),("التحقق","إعادة القياس"),("الإغلاق","دليل الأثر")])
            l,r=st.columns(2)
            with l:
                ipc_donut([{"label":"تعافٍ موثق","value":len(dev)-len(pending)},{"label":"متأخر","value":sum(z["متأخر"]=="نعم" for z in pending)},{"label":"تحتاج متابعة","value":sum(z["متأخر"]!="نعم" for z in pending)}],"حالات التصحيح")
            with r:
                ipc_bars([{"label":p,"value":sum(z["الفترة"]==p for z in pending)} for p in ("Q1","Q2","Q3","Q4","السنة")],"الحالات المفتوحة حسب الفترة","عدد الحالات",["Q1","Q2","Q3","Q4","السنة"])
            cost_rows=[]
            for k0 in KPIS:
                for label,field in [("التقديري","التقديري الإضافي (ر.س)"),("المعتمد","المعتمد الإضافي (ر.س)"),("الفعلي","الفعلي الإضافي (ر.س)")]:
                    vals=[z[field] for z in dev if z["_id"]==k0[0] and z[field] is not None]
                    if vals:cost_rows.append({"label":k0[4],"series":label,"value":sum(vals)})
            ipc_bars(cost_rows,"تكاليف التصحيح الإضافية حسب المؤشر","ر.س")
            with st.expander("تحليل باريتو للتكلفة الفعلية"):
                totals=[]
                for k0 in KPIS:
                    vals=[z["الفعلي الإضافي (ر.س)"] for z in dev if z["_id"]==k0[0] and z["الفعلي الإضافي (ر.س)"] is not None]
                    if vals:totals.append((k0[4],sum(vals)))
                totals.sort(key=lambda z:z[1],reverse=True)
                total=sum(v for _,v in totals)
                if total>0:
                    accum=0;pareto=[]
                    for name,value in totals:
                        accum+=value
                        pareto.append({"label":name,"cost":value,"cumulative":100*accum/total})
                    order=[z["label"] for z in pareto]
                    ipc_chart(pareto,{"height":300,"encoding":{"x":{"field":"label","type":"nominal","sort":order,"title":None,"axis":{"labelAngle":-30}},"tooltip":[{"field":"label","title":"المؤشر"},{"field":"cost","title":"الصرف الفعلي (ر.س)","format":",.2f"},{"field":"cumulative","title":"التراكمي %","format":".1f"}]},"layer":[{"mark":{"type":"bar","color":"#137c80","cornerRadiusEnd":4},"encoding":{"y":{"field":"cost","type":"quantitative","title":"الصرف (ر.س)"}}},{"mark":{"type":"line","point":True,"color":"#d69b38","strokeWidth":3},"encoding":{"y":{"field":"cumulative","type":"quantitative","title":"التراكمي %","scale":{"domain":[0,100]},"axis":{"orient":"right"}}}}],"resolve":{"scale":{"y":"independent"}}})
                    st.caption("التكاليف الفعلية الإضافية المسجلة فقط، وليست تكلفة العدوى. تجنب تكرار تكلفة التدخل نفسه في فترات متعددة.")
                else:st.caption("لا توجد مبالغ صرف موجبة مسجلة.")
            filter_mode=st.selectbox("عرض الحالات",["تحتاج متابعة","جميع الحالات","متأخرة","تعافٍ موثق"],key="ipc27_dev_filter")
            selected=dev if filter_mode=="جميع الحالات" else [r for r in pending if r["متأخر"]=="نعم"] if filter_mode=="متأخرة" else [r for r in dev if r["استعادة الأداء"]=="متحقق بعد التحقق"] if filter_mode=="تعافٍ موثق" else pending
            if selected:
                st.dataframe([{k:r[k] for k in ("المؤشر","الفترة","النتيجة","المستهدف","الفجوة","التحقيق %","الالتزام الوطني","سبب التنبيه","الحالة","المالك","الموعد","التقديري الإضافي (ر.س)","الفعلي الإضافي (ر.س)","استعادة الأداء")} for r in selected],hide_index=True,use_container_width=True)
            else:st.info("لا توجد حالات في هذا العرض حالياً. لا يعني ذلك اكتمال القياس أو تحقق المستهدفات.")
        with edit_tab:
            st.subheader("خطة التصحيح" if editor else "إضافة مقترح")
            k=st.selectbox("المؤشر المتأثر",KPIS,format_func=lambda k:str(k[0])+" · "+k[4],key="ipc27_dev_k")
            p=st.selectbox("الفترة",[1,2,3,4,"Y"],format_func=lambda p:"النتيجة السنوية" if p=="Y" else f"Q{p}",key="ipc27_dev_p")
            key=f"car:{k[0]}:{p}";v=get(key);x=cfg(k);d=direction(k)
            a=annual(k) if p=="Y" else quarter(k,p)
            t=final(k) if p=="Y" else qtargets(x,d)[p-1]
            endm=12 if p=="Y" else p*3
            end=datetime.date(2027,endm,calendar.monthrange(2027,endm)[1])
            c=st.columns(4)
            c[0].metric("المستهدف",fmt(t));c[1].metric("النتيجة",fmt(a));c[2].metric("التحقيق %",fmt(achieved(x.get("b"),t,a,d)));c[3].metric("الوطني",fmt(x.get("n")))
            row=next((r for r in dev if r["_key"]==key),None)
            if row:st.write(row["سبب التنبيه"]+" | الالتزام: "+row["الالتزام الوطني"])
            st.caption("يمكن إعداد خطة استباقية قبل الاستحقاق، لكن لا يعد المؤشر متعثراً دون قياس. إغلاق الإجراء لا يمحو إخفاق الفترة الأصلية.")
            with st.expander("مقارنة الأداء والتكلفة"):
                l,r=st.columns(2)
                with l:
                    ipc_bars([{"label":label,"value":value} for label,value in (("المستهدف الأصلي",t),("النتيجة الأصلية",a),("مستهدف التحقق",v.get("follow_target")),("نتيجة التحقق",v.get("follow_value")))],"مقارنة الأداء قبل التدخل وبعده",x.get("unit","قيمة المؤشر"),["المستهدف الأصلي","النتيجة الأصلية","مستهدف التحقق","نتيجة التحقق"])
                with r:
                    ipc_bars([{"label":label,"value":v.get(field)} for label,field in (("التقديرية","estimate"),("المعتمدة","budget"),("الفعلية","spent"))],"تكلفة الإجراء المحدد","ر.س",["التقديرية","المعتمدة","الفعلية"])
                st.caption("المقارنة تتطلب قياساً مماثلاً قبل التدخل وبعده.")
            if editor:
                submitted=[]
                for record_key,(draft,revision) in records.items():
                    parts=record_key.split(":")
                    if len(parts)==4 and parts[0]=="proposal" and parts[2]==str(k[0]) and parts[3]==str(p):
                        submitted.append({"المقدم":draft.get("author",""),"السبب":draft.get("cause",""),"الإجراء المقترح":draft.get("action",""),"المسؤول المقترح":draft.get("owner",""),"الموعد":draft.get("due",""),"المورد":draft.get("resource_detail",""),"التكلفة التقديرية":draft.get("estimate"),"المرجع":draft.get("finance_ref",""),"تاريخ الإرسال":draft.get("submitted","")})
                if submitted:
                    with st.expander("مقترحات الفريق للمراجعة",expanded=True):
                        st.dataframe(submitted,hide_index=True,use_container_width=True)
                        st.caption("راجع المقترح وأدخل الإجراء المتفق عليه في السجل أدناه.")
            elif can_propose:
                st.markdown("##### إضافة مقترح إجراء تصحيحي")
                pk=proposal_prefix+str(k[0])+":"+str(p);pv=get(pk)
                with st.form("ipc27_"+pk):
                    cause=st.text_area("السبب والفجوة",pv.get("cause",""))
                    action=st.text_area("الإجراء المقترح",pv.get("action",""))
                    left,right=st.columns(2)
                    with left:owner=st.text_input("المسؤول المقترح",pv.get("owner",""))
                    with right:due=ipc_date("الموعد المقترح",pv.get("due",""))
                    resource=st.text_input("الموارد والكمية",pv.get("resource_detail",""))
                    estimate=st.text_input("التكلفة التقديرية (ر.س)",str(pv["estimate"]) if pv.get("estimate") is not None else "")
                    reference=st.text_input("مرجع التقدير",pv.get("finance_ref",""))
                    if st.form_submit_button("حفظ وإرسال لرئيس القسم",type="primary",use_container_width=True):
                        try:
                            if not all(z.strip() for z in (cause,action,owner,due)):raise ValueError("أكمل السبب والإجراء والمسؤول والموعد")
                            datetime.date.fromisoformat(due)
                            e=parse_num(estimate)
                            if e is not None and not reference.strip():raise ValueError("أدخل مرجع التكلفة التقديرية")
                            save(pk,{"author":str(user.get("full_name","")),"cause":cause,"action":action,"owner":owner,"due":due,"resource_detail":resource,"estimate":e,"finance_ref":reference,"submitted":saudi_today().isoformat()})
                        except ValueError as e:st.error(str(e))
                if pv:st.success("مقترحك محفوظ لدى القسم للمراجعة.")
                st.caption("المقترح منفصل عن السجل المعتمد؛ الاعتماد والصرف والإغلاق لرئيس القسم.")
                st.download_button("تنزيل سجل الانحرافات CSV",csv_bytes(public_deviations()),"IPC2027-deviations-costs.csv","text/csv",use_container_width=True)
                return
            else:
                st.info("عرض السجل فقط.")
                return
            def numeric_text(name):return str(v[name]) if v.get(name) is not None else ""
            with st.form("ipc27_"+key):
                st.markdown("##### 01 · تفاصيل الإجراء")
                cause=st.text_area("تحليل السبب الجذري والفجوة",v.get("cause",""),disabled=not editor)
                action=st.text_area("الإجراء التصحيحي والمخرج القابل للتحقق",v.get("action",""),disabled=not editor)
                left,right=st.columns(2)
                with left:owner=st.text_input("مالك الإجراء",v.get("owner",""),disabled=not editor)
                with right:due=ipc_date("موعد التنفيذ",v.get("due",""),disabled=not editor)
                priority=st.selectbox("أولوية التدخل",["عالية","متوسطة","منخفضة"],index=["عالية","متوسطة","منخفضة"].index(v.get("priority","عالية")),disabled=not editor)
                projects=[""]+[pr[0] for pr in PROJECTS]
                project=st.selectbox("المبادرة المرتبطة (اختياري)",projects,index=projects.index(v.get("project","")) if v.get("project","") in projects else 0,format_func=lambda z:"غير مرتبط" if not z else z+" · "+next(pr[2] for pr in PROJECTS if pr[0]==z),disabled=not editor)
                with st.expander("02 · الموارد والتكلفة"):
                    st.markdown("#### الموارد والتكلفة الإضافية")
                    types=["غير محدد","بشرية","مالية","تقنية","أجهزة","عقود وخدمات","مرافق","لا مورد إضافي"]
                    resource_type=st.selectbox("نوع المورد",types,index=types.index(v.get("resource_type","غير محدد")) if v.get("resource_type") in types else 0,disabled=not editor)
                    resource_detail=st.text_input("وصف المورد والكمية وحالة التوفر",v.get("resource_detail",""),disabled=not editor)
                    funds=["غير محدد","تشغيلية","رأسمالية","يتطلب تمويلاً إضافياً","دون تكلفة إضافية","ضمن ميزانية مبادرة قائمة"]
                    funding=st.selectbox("مصدر التمويل",funds,index=funds.index(v.get("funding","غير محدد")) if v.get("funding") in funds else 0,disabled=not editor)
                    cols=st.columns(3)
                    estimate=cols[0].text_input("التقديرية (ر.س)",numeric_text("estimate"),disabled=not editor)
                    budget=cols[1].text_input("المعتمدة (ر.س)",numeric_text("budget"),disabled=not editor)
                    spent=cols[2].text_input("الفعلية (ر.س)",numeric_text("spent"),disabled=not editor)
                    finance_ref=st.text_input("مرجع تقدير / اعتماد / صرف التكلفة وتفسير التجاوز",v.get("finance_ref",""),disabled=not editor)
                with st.expander("03 · التحقق والإغلاق"):
                    st.markdown("#### التحقق من الأثر والإغلاق")
                    states=["مفتوح","جارٍ","مغلق"]
                    state=st.selectbox("حالة تنفيذ الإجراء",states,index=states.index(v.get("status","مفتوح")) if v.get("status") in states else 0,disabled=not editor)
                    evidence=st.text_area("دليل إنجاز الإجراء",v.get("evidence",""),disabled=not editor)
                    follow_date=ipc_date("تاريخ القياس اللاحق",v.get("follow_date",""),disabled=not editor)
                    follow=st.text_input("النتيجة اللاحقة بنفس وحدة المؤشر",numeric_text("follow_value"),disabled=not editor)
                    ft=st.text_input("مستهدف فترة القياس اللاحق من المسار المعتمد",numeric_text("follow_target"),disabled=not editor)
                    follow_source=st.text_input("مرجع النتيجة والمستهدف والنطاق والفترة (قياس مماثل)",v.get("follow_source",""),disabled=not editor)
                if st.form_submit_button("حفظ خطة التصحيح والتكلفة",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        due_date=datetime.date.fromisoformat(due)
                        if not all(z.strip() for z in (cause,action,owner)):raise ValueError("استكمل السبب والإجراء والمالك والموعد")
                        E,B,S,F,T=map(parse_num,(estimate,budget,spent,follow,ft))
                        if any(z is not None for z in (E,B,S)) and (funding=="غير محدد" or not finance_ref.strip()):raise ValueError("وثّق مصدر التمويل والمرجع المالي عند إدخال مبلغ، بما فيه الصفر")
                        if funding in ("دون تكلفة إضافية","ضمن ميزانية مبادرة قائمة") and any(z is not None and z>0 for z in (E,B,S)):raise ValueError("هذه الحقول للتكلفة الإضافية فقط؛ لا تكرر ميزانية المبادرة")
                        if funding=="ضمن ميزانية مبادرة قائمة" and not project:raise ValueError("حدد المبادرة التي تغطي التكلفة")
                        if funding=="دون تكلفة إضافية" and (E!=0 or not finance_ref.strip()):raise ValueError("وثق صفر التكلفة الإضافية ومرجعها")
                        if S is not None and B is not None and S>B and not finance_ref.strip():raise ValueError("وثق مبرر تجاوز الميزانية")
                        if F is not None or T is not None or follow_date or follow_source.strip():
                            if F is None or T is None or not follow_source.strip() or not follow_date:raise ValueError("استكمل نتيجة التحقق ومستهدفها وتاريخها ومرجعها")
                            fd=datetime.date.fromisoformat(follow_date)
                            if fd<=end or fd>saudi_today() or not x.get("measurement_verified"):raise ValueError("التحقق يتطلب بطاقة قياس موثقة وفترة لاحقة مكتملة غير مستقبلية")
                            if k[0]==52 and (F>100 or T>100):raise ValueError("نسبة نظافة اليدين بين صفر ومئة")
                        if state=="مغلق" and not evidence.strip():raise ValueError("دليل إنجاز الإجراء مطلوب للإغلاق")
                        # Use original national threshold only for regulatory indicators; annual text goal is separate.
                        fn=x.get("n") if ("QFR" in k[2] or "SOF" in k[2]) and (p=="Y" or comparable_period(k)) else None
                        fg=x.get("plan_goal") if p=="Y" else None
                        save(key,{"cause":cause,"action":action,"owner":owner,"due":due,"priority":priority,"project":project,"resource_type":resource_type,"resource_detail":resource_detail,"funding":funding,"estimate":E,"budget":B,"spent":S,"finance_ref":finance_ref,"status":state,"evidence":evidence,"follow_date":follow_date,"follow_value":F,"follow_target":T,"follow_national":fn,"follow_goal":fg,"follow_source":follow_source})
                    except ValueError as e:st.error(str(e))
            st.download_button("تنزيل سجل الانحرافات والتصحيح والتكلفة CSV",csv_bytes(public_deviations()),"IPC2027-deviations-costs.csv","text/csv",use_container_width=True)
    elif page=="الموارد والاعتماد":
        resource_tabs=st.tabs(["الموارد والميزانية","جاهزية الخطة","بيانات الاعتماد"])
        with resource_tabs[0]:
            st.subheader("الموارد والمواءمة المالية")
            p=st.selectbox("المبادرة",PROJECTS,format_func=lambda p:p[0]+" "+p[2],key="ipc27_res")
            key="resource:"+p[0];v=get(key);st.write(p[8])
            with st.form("ipc27_"+key):
                qty=st.text_input("الكمية والاحتياج",v.get("qty",""),disabled=not editor)
                cost=st.text_input("التكلفة التقديرية بالريال (فارغ = غير محدد)",str(v.get("cost") if v.get("cost") is not None else ""),disabled=not editor)
                funding=st.text_input("مصدر التمويل",v.get("funding",""),disabled=not editor)
                avail=st.text_input("التوفر والاعتماديات",v.get("avail",""),disabled=not editor)
                if st.form_submit_button("حفظ الموارد",disabled=not editor,type="primary",use_container_width=True):
                    try:save(key,{"qty":qty,"cost":parse_num(cost),"funding":funding,"avail":avail})
                    except ValueError as e:st.error(str(e))
            costs=[get("resource:"+p[0]).get("cost") for p in PROJECTS]
            st.metric("مجموع التقديرات المدخلة (ر.س)",fmt(sum(x for x in costs if x is not None)) if any(x is not None for x in costs) else "غير محدد")
            st.caption(f"التكاليف غير المحددة: {sum(x is None for x in costs)}؛ الإجمالي ليس ميزانية معتمدة.")
            ipc_bars([{"label":p[0],"value":get("resource:"+p[0]).get("cost")} for p in PROJECTS],"التكلفة التقديرية المسجلة حسب المبادرة","ر.س")
            st.caption("تكاليف المبادرات مستقلة عن تكلفة الإجراءات التصحيحية الإضافية.")
            ipc_donut([{"label":"متوفر","value":sum(v is not None for v in costs)},{"label":"لا نتيجة","value":sum(v is None for v in costs)}],"تغطية تقديرات التكلفة")
        with resource_tabs[1]:
            st.subheader("الجاهزية والاعتماد")
            st.caption("الاعتماد الخارجي: "+("موثق" if approval_current() else "غير مكتمل"))
            checks=readiness_checks()
            reviews=get("readiness:review")
            if reviews.get("source_version")!=PLAN_VERSION:reviews={}
            with st.form("ipc27_readiness_review"):
                links=st.checkbox("تمت مراجعة ربط الأهداف بالمؤشرات والمبادرات",reviews.get("links",False),disabled=not editor)
                financial=st.checkbox("تمت مواءمة الموارد مع خطة الأعمال المالية",reviews.get("financial",False),disabled=not editor)
                risks=st.checkbox("تمت مراجعة معالجة المخاطر المرتفعة وملاكها",reviews.get("risks",False),disabled=not editor)
                projects=st.checkbox("تمت مراجعة الملاك والمخرجات والتواريخ والمعالم",reviews.get("projects",False),disabled=not editor)
                evidence=st.text_input("مرجع محضر المراجعة الداخلية",reviews.get("evidence",""),disabled=not editor)
                if st.form_submit_button("حفظ مراجعة الجاهزية",disabled=not editor,type="primary",use_container_width=True):
                    if get("approval").get("decision"):st.error("ألغ تسجيل الاعتماد أولاً")
                    elif any((links,financial,risks,projects)) and not evidence.strip():st.error("مرجع المراجعة مطلوب")
                    else:save("readiness:review",{"links":links,"financial":financial,"risks":risks,"projects":projects,"evidence":evidence,"source_version":PLAN_VERSION})
            ready=all(ok for _,ok in checks)
            passed=sum(bool(ok) for _,ok in checks)
            st.progress(passed/len(checks),text=f"جاهزية اللجنة التنفيذية: {passed}/{len(checks)}")
            ipc_matrix([{"label":label,"period":"الجاهزية","state":"مستوفى" if ok else "يحتاج استكمال"} for label,ok in checks],"خريطة متطلبات الاعتماد",["الجاهزية"])
            ipc_flow([("استكمال الخطة","المؤشرات والموارد"),("مراجعة داخلية","التحقق من الجاهزية"),("اللجنة التنفيذية","التوصية"),("المجلس التأسيسي","الاعتماد الخارجي"),("الرفع","النموذج المعتمد")])
            st.dataframe([{"متطلب نموذج تطوير الخطة":label,"الحالة":"مستوفى" if ok else "يحتاج استكمال"} for label,ok in checks],hide_index=True,use_container_width=True)
            st.write("حكم الجاهزية: "+("جاهزة للعرض على اللجنة التنفيذية" if ready else "تحتاج استكمالاً"))
        with resource_tabs[2]:
            a=get("approval")
            with st.form("ipc27_approval"):
                coordinator=st.text_input("منسق الخطة والمسمى",a.get("coordinator",""),disabled=not editor)
                sector=st.text_input("القطاع",a.get("sector",""),disabled=not editor)
                ceo=st.text_input("الرئيس التنفيذي للتجمع",a.get("ceo",""),disabled=not editor)
                prepared=ipc_date("تاريخ إعداد الخطة",a.get("prepared",""),disabled=not editor)
                plan_version=st.text_input("رقم إصدار الخطة المعتمدة (ليس إصدار البرنامج)",a.get("plan_version",""),disabled=not editor)
                submission_owner=st.text_input("مسؤول الرفع: الاسم والمسمى",a.get("submission_owner",""),disabled=not editor)
                contact=st.text_input("وسيلة التواصل الوظيفية لمسؤول الرفع",a.get("contact",""),disabled=not editor)
                submission_date=ipc_date("تاريخ الرفع الفعلي",a.get("submission_date",""),disabled=not editor)
                signatures=st.text_input("مرجع الإقرار الموقع: المنسق، مدير التخطيط والأداء، الرئيس التنفيذي",a.get("signatures",""),disabled=not editor)
                rec=ipc_date("تاريخ توصية اللجنة التنفيذية",a.get("rec",""),disabled=not editor)
                approved=ipc_date("تاريخ اعتماد المجلس التأسيسي",a.get("approved",""),disabled=not editor)
                decision=st.text_input("رقم قرار الاعتماد (اتركه فارغاً لإلغاء تسجيل الاعتماد)",a.get("decision",""),disabled=not editor)
                if st.form_submit_button("حفظ بيانات الاعتماد",disabled=not editor,type="primary",use_container_width=True):
                    try:
                        if decision.strip():
                            if not ready or not all(z.strip() for z in (coordinator,sector,ceo,prepared,plan_version,submission_owner,contact,signatures,rec,approved)):raise ValueError("استكمل الجاهزية والبيانات التعريفية ومرجع الإقرار الموقع والتواريخ قبل تسجيل الاعتماد")
                            if datetime.date.fromisoformat(prepared)>datetime.date.fromisoformat(rec):raise ValueError("تاريخ الإعداد بعد التوصية")
                            if submission_date and not datetime.date.fromisoformat(approved)<=datetime.date.fromisoformat(submission_date)<=saudi_today():raise ValueError("الرفع الفعلي بعد الاعتماد وليس في المستقبل")
                            if datetime.date.fromisoformat(rec)>datetime.date.fromisoformat(approved):raise ValueError("تاريخ التوصية بعد الاعتماد")
                            if datetime.date.fromisoformat(approved)>datetime.date.today():raise ValueError("لا تسجل اعتماداً مستقبلياً")
                        save("approval",{"coordinator":coordinator,"sector":sector,"ceo":ceo,"prepared":prepared,"plan_version":plan_version,"submission_owner":submission_owner,"contact":contact,"submission_date":submission_date,"signatures":signatures,"rec":rec,"approved":approved,"decision":decision.strip(),"source_version":PLAN_VERSION})
                    except ValueError as e:st.error(str(e))
            st.caption("تسجيل بيانات قرار موجود خارج النظام؛ ليس توقيعاً إلكترونياً أو اعتماداً صادراً من المنصة.")
    else:
        with st.expander("هيكل التقارير لدى الصحة القابضة"):
            ipc_pyramid()
        st.subheader("التقرير الشهري للجنة التنفيذية | نطاق القسم")
        st.caption("التقرير الشهري لمؤشرات القسم السبعة.")
        month=st.selectbox("شهر التقرير",list(range(1,13)),format_func=lambda m:f"{m:02d}/2027",key="ipc27_committee_month")
        k=st.selectbox("المؤشر لمراجعة التقرير",KPIS,format_func=lambda k:k[1]+" · "+k[4],key="ipc27_committee_kpi")
        mkey=f"monthlyreview:{k[0]}:{month}";mv=get(mkey)
        with st.form("ipc27_"+mkey):
            period_target=st.text_input("مستهدف الشهر إن ورد في المسار المعتمد (اختياري)",str(mv.get("target") if mv.get("target") is not None else ""),disabled=not editor)
            target_source=st.text_input("مرجع مستهدف الشهر",mv.get("target_source",""),disabled=not editor)
            reason=st.text_area("تفسير الفجوة أو تراجع الأداء أو عدم توفر النتيجة",mv.get("reason",""),disabled=not editor)
            action=st.text_area("الإجراء التصحيحي ومتابعة إجراء الشهر السابق",mv.get("action",""),disabled=not editor)
            owner=st.text_input("مالك الإجراء",mv.get("owner",""),disabled=not editor)
            due=ipc_date("موعد الإنجاز",mv.get("due",""),disabled=not editor)
            if st.form_submit_button("حفظ مراجعة الشهر",disabled=not editor,type="primary",use_container_width=True):
                try:
                    t=parse_num(period_target)
                    if t is not None and (not target_source.strip() or not cfg(k)):raise ValueError("المستهدف الشهري يحتاج مرجعاً وتعريفاً موثقاً")
                    if due:datetime.date.fromisoformat(due)
                    if action.strip() and not (owner.strip() and due):raise ValueError("الإجراء يحتاج مالكاً وموعداً")
                    save(mkey,{"target":t,"target_source":target_source,"reason":reason,"action":action,"owner":owner,"due":due})
                except ValueError as e:st.error(str(e))
        committee=[]
        for k in KPIS:
            x=cfg(k);d=direction(k);rv=get(f"monthlyreview:{k[0]}:{month}")
            actual=result(k,[month],str(month))
            previous=result(k,[month-1],str(month-1)) if month>1 else None
            t=rv.get("target") if rv.get("target_source") else None
            improvement=(actual-previous)*(1 if d=="up" else -1) if actual is not None and previous is not None and d in ("up","down") else None
            gap=max(0,(t-actual)*(1 if d=="up" else -1)) if actual is not None and t is not None and d in ("up","down") else None
            peer=get("peer:"+str(k[0]))
            due_period=saudi_today()>datetime.date(2027,month,calendar.monthrange(2027,month)[1])
            status_text="غير مستحق بعد" if not due_period and actual is None else "لم ترد نتيجة / تحقق من الدورية" if actual is None else "نتيجة بلا مستهدف شهري موثق" if t is None else "غير قابل للتقييم" if gap is None else "فجوة" if gap else "محقق"
            committee.append({"الرمز":k[1],"المؤشر":k[3],"الشهر":month,"النتيجة":actual,"مستهدف الشهر الموثق":t,"مستهدف الربع للمقارنة فقط":qtargets(x,d)[(month-1)//3],"الفجوة الشهرية":gap,"التحسن عن الشهر السابق":improvement,"المعيار المقارن 2026":peer.get("p12") if peer.get("direction")==d else None,"الحالة":status_text,"الأسباب":rv.get("reason",""),"الإجراء والمتابعة":rv.get("action",""),"المالك":rv.get("owner",""),"الموعد":rv.get("due","")})
        ipc_donut([{"label":"محقق","value":sum(r["الحالة"]=="محقق" for r in committee)},{"label":"غير محقق","value":sum(r["الحالة"]=="فجوة" for r in committee)},{"label":"لا نتيجة","value":sum(r["النتيجة"] is None for r in committee)},{"label":"بلا تقييم مستهدف","value":sum(r["النتيجة"] is not None and r["الحالة"] not in ("محقق","فجوة") for r in committee)}],"ملخص حالة المؤشرات للشهر المختار")
        st.dataframe(committee,hide_index=True,use_container_width=True)
        st.download_button("تنزيل تقرير القسم الشهري للجنة التنفيذية CSV",csv_bytes(committee),f"IPC2027-committee-{month:02d}.csv","text/csv",use_container_width=True)
        st.divider()
        st.subheader("مركز التقارير والتصدير")
        with st.expander("المراجع وضوابط الاستخدام"):
            st.write("المرجع الرئيسي: "+PLAN_SOURCE)
            st.write("منهجية 2027 ونموذج تطوير الخطة؛ دليل وقاية للترصد 2026؛ مراجع IPC KSA والتدريب. أهداف ومؤشرات الملف الرئيسي محفوظة دون تعديل.")
            st.caption("مراجع البرنامج الوقائي: Training Course Levels ص653–668 و693–706؛ بطاقة GDIPC 2025 في Resources ص7318–7323. المراجع التاريخية ليست مستهدفات 2027.")
            st.caption("اختلاف عدد مؤشرات المكتبة: 172 في المنهجية و171 في نموذج الرفع؛ يلزم تأكيد النسخة لدى إدارة الأداء.")
            st.caption("البيانات مجمعة فقط؛ لا تدخل معلومات تعريفية للمرضى. لا تغني اللوحة عن قنوات الإبلاغ الرسمية. الإصدار: "+IPC_RELEASE)
        st.caption("يمكن تنزيل المسودات والتقارير الداخلية مباشرة؛ الاعتماد مطلوب فقط لتصدير نسخة الرفع المعتمدة.")
        rows=[]
        for k in KPIS:
            x=cfg(k)
            for q in range(1,5):
                a=quarter(k,q);t=qtargets(x,direction(k))[q-1];v=get(f"car:{k[0]}:{q}")
                rows.append({"رقم":k[0],"الرمز":k[1],"المؤشر":k[3],"الفترة":f"Q{q}","الهدف":k[5],"الأساس":x.get("b"),"الوطني":x.get("n"),"المستهدف":t,"النتيجة":a,"التحقيق":achieved(x.get("b"),t,a,direction(k)),"الحالة":status(k,q),"السبب":v.get("cause",""),"الإجراء":v.get("action",""),"المالك":v.get("owner",""),"الموعد":v.get("due","")})

        monthly=[]
        for k in KPIS:
            for m in range(1,13):
                x=cfg(k);v=get(f"month:{k[0]}:{m}") if x.get("mode",k[8])!="direct" else get(f"direct:{k[0]}:{m}")
                monthly.append({"رقم":k[0],"المؤشر":k[3],"الشهر":m,"النتيجة":result(k,[m],str(m)),"المستهدف الربعي للمقارنة":qtargets(x,direction(k))[(m-1)//3],"البسط":v.get("n"),"المقام":v.get("d"),"مرجع القياس":v.get("source","")})

        plan=[{"رمز المبادرة":p[0],"هدف":p[1],"المبادرة":p[2],"المالك":p[3],"النوع":p[4],"الربع":q,"المخرج":p[5][q-1],"الحالة":v.get("status","لم يبدأ"),"الدليل":v.get("evidence",""),"المقياس المقترح":p[6],"المستهدف الداخلي":p[7],"الموارد":p[8]} for p,q,v in milestones()]

        a=get("approval")
        ready_count=sum(ready_for_approval(k) for k in KPIS)
        approved=approval_current()
        draft=[]
        for k in KPIS:
            x=cfg(k)
            defer=x.get("fallback") and x.get("b") is None
            qs=qtargets(x,direction(k))
            draft.append({"رقم":k[0],"الرمز":k[1],"الإطار":k[2],"المؤشر":k[3],"خط الأساس 2026":"يحدد بعد الربع الأول 2027" if defer else x.get("b"),"الوطني":x.get("n"),"القيمة المرجعية":x.get("r"),"مستهدف 2027":final(k),"الهدف النصي":x["plan_goal"],"المحسوب كما ورد":x["plan_printed"],"المرجع الرئيسي":PLAN_SOURCE,"Q1":qs[0],"Q2":qs[1],"Q3":qs[2],"Q4":qs[3],"حالة التوثيق":"جاهز للمراجعة" if ready_for_approval(k) else "يحتاج استكمال","حالة الوثيقة":"مسودة داخلية غير معتمدة","مصدر الأساس":x.get("baseline_source",""),"مصدر الوطني":x.get("national_source",""),"مصدر المرجع":x.get("reference_source","")})
        cols=st.columns(3)
        cols[0].metric("مؤشرات موثقة",f"{ready_count}/{len(KPIS)}")
        cols[1].metric("معالم تنفيذية",len(plan))
        cols[2].metric("نسخة الرفع","معتمدة" if approved else "قيد الإعداد")
        compliance_rows=[]
        achievement_rows=[]
        for k in KPIS:
            x=cfg(k)
            for q in range(1,5):
                av=quarter(k,q);tv=qtargets(x,direction(k))[q-1]
                achievement_rows.append({"الرمز":k[1],"المؤشر":k[4],"الفترة":f"Q{q}","خط الأساس":x.get("b"),"مستهدف الفترة":tv,"النتيجة":av,"التحقيق %":achieved(x.get("b"),tv,av,direction(k)),"الحالة":status(k,q)})
                if "QFR" in k[2] or "SOF" in k[2]:
                    nv=x.get("n")
                    label="حد الفترة غير محدد" if not comparable_period(k) else "غير قابل للتقييم" if av is None or nv is None else "ملتزم" if (av>=nv if direction(k)=="up" else av<=nv) else "غير ملتزم"
                    compliance_rows.append({"الرمز":k[1],"الإطار":k[2],"المؤشر":k[4],"الفترة":f"Q{q}","الوطني":nv,"النتيجة":av,"الالتزام":label})
        st.markdown("#### 1. تنزيل المسودات والتقارير الداخلية")
        st.info("متاحة الآن لجميع المستخدمين المصرح لهم. الخانات الفارغة تعني أن البيانات غير متاحة أو غير موثقة، وليست أصفاراً.")
        left,right=st.columns(2)
        left.download_button("تنزيل مسودة مستهدفات 2027 CSV",csv_bytes(draft),"IPC2027-targets-DRAFT.csv","text/csv",use_container_width=True)
        right.download_button("تنزيل التقرير الربعي CSV",csv_bytes(rows),"IPC2027-quarterly.csv","text/csv",use_container_width=True)
        left.download_button("تنزيل الرصد الشهري CSV",csv_bytes(monthly),"IPC2027-monthly.csv","text/csv",use_container_width=True)
        right.download_button("تنزيل المبادرات والمعالم CSV",csv_bytes(plan),"IPC2027-initiatives.csv","text/csv",use_container_width=True)
        left.download_button("تقرير التحقيق المستقل CSV",csv_bytes(achievement_rows),"IPC2027-achievement.csv","text/csv",use_container_width=True)
        right.download_button("تقرير الالتزام التنظيمي CSV",csv_bytes(compliance_rows),"IPC2027-compliance.csv","text/csv",use_container_width=True)
        annual_rows=annual_goal_rows()
        st.download_button("تقرير بلوغ الأهداف السنوية والحدود النصية CSV",csv_bytes(annual_rows),"IPC2027-annual-goals.csv","text/csv",use_container_width=True)
        deviations=public_deviations()
        st.download_button("سجل الانحرافات والتصحيح والتكلفة CSV",csv_bytes(deviations),"IPC2027-deviations-costs.csv","text/csv",use_container_width=True)
        benchmark_rows=waqaya_catalog()
        st.download_button("المقارنات الوطنية وقاية 2025 CSV",csv_bytes(benchmark_rows),"Waqaya2025-KSA-Benchmarks.csv","text/csv",use_container_width=True)
        package=io.BytesIO()
        with zipfile.ZipFile(package,"w",compression=zipfile.ZIP_DEFLATED) as z:
            for name,data in [("targets-DRAFT.csv",draft),("quarterly.csv",rows),("monthly.csv",monthly),("initiatives.csv",plan),("achievement.csv",achievement_rows),("compliance.csv",compliance_rows),("annual-goals.csv",annual_rows),("deviations-costs.csv",deviations),("Waqaya2025-KSA-Benchmarks.csv",benchmark_rows),(f"committee-{month:02d}.csv",committee)]:
                z.writestr(name,csv_bytes(data))
        st.download_button("تنزيل حزمة التقارير الداخلية كاملة ZIP",package.getvalue(),"IPC2027-internal-reports.zip","application/zip",use_container_width=True)
        st.markdown("#### 2. معاينة التقارير")
        choice=st.selectbox("اختر التقرير",["مسودة المستهدفات","التقرير الربعي","الرصد الشهري","المبادرات والمعالم","التحقيق","الالتزام التنظيمي","بلوغ الأهداف السنوية","الانحرافات والتكلفة"],key="ipc27_report_preview")
        preview={"مسودة المستهدفات":draft,"التقرير الربعي":rows,"الرصد الشهري":monthly,"المبادرات والمعالم":plan,"التحقيق":achievement_rows,"الالتزام التنظيمي":compliance_rows,"بلوغ الأهداف السنوية":annual_rows,"الانحرافات والتكلفة":deviations}[choice]
        st.dataframe(preview,hide_index=True,use_container_width=True)
        st.markdown("#### 3. نسخة الرفع بعد الاعتماد")
        if approved:
            sub=[]
            for k in KPIS:
                x=cfg(k);defer=x.get("fallback") and x.get("b") is None
                sub.append({"رقم":k[0],"رمز":k[1],"الإطار":k[2],"المؤشر":k[3],"خط الأساس 2026":"يحدد بعد الربع الأول 2027" if defer else x.get("b"),"مستهدف 2027":"يحدد بعد الربع الأول 2027" if defer else final(k),"القرار":a["decision"]})
            st.download_button("تنزيل بيانات الرفع المعتمدة CSV",csv_bytes(sub),"IPC2027-submission-data.csv","text/csv",use_container_width=True)
            st.caption("ملف مساعد للنقل إلى النموذج الرسمي؛ ليس إرسالاً آلياً.")
        else:
            st.caption("النسخة الرسمية غير جاهزة بعد. يمكنك العمل على المسودة وتنزيلها أعلاه دون انتظار الاعتماد.")
            if ready_count<len(KPIS):
                st.write("المؤشرات التي تحتاج استكمال التوثيق: "+ "، ".join(str(k[0])+" · "+k[4] for k in KPIS if not ready_for_approval(k)))
            for label,ok in readiness_checks():
                if not ok:st.caption("متطلب غير مكتمل: "+label)
            if not a.get("decision"):st.write("قرار الاعتماد الخارجي: لم يسجل بعد.")
            elif a.get("source_version")!=PLAN_VERSION:st.write("قرار الاعتماد السابق غير مرتبط بإصدار المرجع الحالي؛ يلزم توثيق المطابقة قبل الرفع.")
            st.caption("لا يلزم تسجيل قرار غير صادر. استكمل البيانات في المستهدفات وسجل القرار الفعلي في الموارد والاعتماد.")
        if editor:
            c=connect()
            try:
                logs=[dict(r) for r in c.execute("SELECT k,actor,stamp,revision FROM ipc27_audit ORDER BY id DESC LIMIT 100")]
            finally:c.close()
            with st.expander("سجل آخر 100 تعديل"):st.dataframe(logs,use_container_width=True)
        with st.expander("المراجع والمنهجية",expanded=False):
            st.markdown("**المرجع الرئيسي: IPC_Operational Plan 2027.pptx** — الشرائح 1–4: المرجعيات والأهداف والمؤشرات والمستهدفات.\n\n**منهجية الخطة التشغيلية للتجمعات الصحية 2027، نوفمبر 2026:** ص4–5، 8–11، 14 من الملف؛ خط أساس سنة كاملة، فجوة 15%، مسار ربعي، فصل التحقيق والالتزام.\n\n**نموذج تطوير الخطة التشغيلية 2027:** الشرائح 4–5، 12–13، 27–32.\n\n**نموذج مؤشرات الأداء ومستهدفات 2027:** الشرائح 2–3، 8–9، 19.\n\n**وقاية، HAI Surveillance Manual v3.0، سبتمبر 2026:** ص36 CLABSI، 54 CAUTI، 63 VAE، 157–210 الحزم، 221–225 المعدلات والتحقق.\n\n**IPC KSA:** أدلة ICA، Hand Hygiene، CAUTIoN، CLABSI، NVRS، إدارة التفشيات، BICSL، CSSD وصحة العاملين. [المكتبة العامة](https://ipcksa.com/).\n\nالمبادرات والملاك والمقاييس الداخلية ومواعيد المعالم مقترحات تصميمية وليست متطلبات وطنية أو اعتماداً. خطوط الأساس والمستهدفات الوطنية والسنوية والربعية مستوردة من الملف الرئيسي IPC_Operational Plan 2027.pptx. القيم المرجعية للشركة وبطاقات القياس ونتائج 2027 الفعلية تحتاج توثيقاً مستقلاً.")
