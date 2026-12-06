# OpenPerio — مخطط دواعم الأسنان المفتوح

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#)
[![Network requests: 0](https://img.shields.io/badge/network%20requests-0-success.svg)](#)
[![Tests: 117](https://img.shields.io/badge/tests-117%20passing-brightgreen.svg)](#)

**مخطط لثوي كامل يعمل داخل المتصفح، بلا إنترنت وبلا سيرفر، وبالعربية والإنجليزية.**

ملف HTML واحد. لا تثبيت، لا حساب، لا رفع لبيانات المريض إلى أي مكان. تفتحه، تسجّل القياسات، تطبع المخطط أو تحفظه، وتغلق.

[English summary ↓](#english)

![لقطة من OpenPerio](docs/screenshot-ar.png)

## لماذا؟

معظم برامج تخطيط دواعم الأسنان تجارية، ثقيلة، ومرتبطة باشتراك أو بسيرفر خارجي. وجزء كبير من العيادات ما زالت ترسم المخطط على ورق، أو تحفظ القياسات في ملفات Excel لا تحسب شيئاً.

OpenPerio يعطي الطبيب ما يحتاجه فعلاً في الفحص: ستة مواقع لكل سن، انحسار ونزف، مستوى التصاق يُحسب تلقائياً، تصنيف 2017 جاهز، ومخطط مطبوع يليق بملف المريض — كل ذلك في صفحة واحدة تعمل على أي جهاز.

## المزايا

- **32 سناً** بترقيم FDI، صفّان لكل فك، ستة مواقع (MB · B · DB / ML · L · DL).
- **قياس الجيب، الانحسار، النزف عند السبر** لكل موقع، مع تلوين فوري بثلاث درجات: 4 مم، و5 مم، و6 مم فأكثر.
- **حساب تلقائي** لـ: نسبة النزف، متوسط العمق، عدد المواقع 4 مم فأكثر و5 مم فأكثر و6 مم فأكثر، أعمق جيب، وأعلى مستوى التصاق (CAL = PD + الانحسار).
- **تصنيف 2017** (المرحلة والدرجة) مع ذكر أسباب النتيجة سطراً سطراً، لا رقماً غامضاً.
- **حركة السن والتفرع الجذري وحالة السن** (حاضر / غائب / زرعة) لكل سن.
- **ملخص سريري** جاهز للنسخ في السجل.
- **طباعة نظيفة** إلى A4 أفقي أو PDF، بصفحتين: المخطط ثم التصنيف.
- **حفظ واسترجاع** بصيغة JSON، وتصدير CSV واحد يجمع التاريخ واسم المريض وحالة كل سن (حاضر / زرعة / غائب) مع القياسات، جاهز لـ Excel.
- **حفظ تلقائي محلي** في المتصفح، فلا تفقد العمل إذا أُغلق التبويب.
- **عربي وإنجليزي** بضغطة، مع دعم كامل للاتجاه من اليمين إلى اليسار.
- **أمثلة سريرية جاهزة** (Stage I–IV) للتجربة والتعليم دون إدخال بيانات مريض.
- **يعمل دون إنترنت**، وحجمه نحو 85 كيلوبايت (ملف واحد بلا مكتبات).

## البدء

1. حمّل `index.html` (أو استنسخ المستودع).
2. افتحه بأي متصفح حديث — Chrome أو Edge أو Safari أو Firefox.
3. أدخل اسم المريض والتاريخ، وابدأ القياس.

لا حاجة إلى خادم: الملف يعمل كما هو من القرص أو من أي استضافة ثابتة.

نسخة للجوال: افتح الصفحة على الهاتف وأضفها إلى الشاشة الرئيسية، ستعمل كتطبيق.

## ملف CSV

زر التصدير ينتج ملفاً واحداً يفيه كل زيارة، بترميز UTF-8 مع BOM ليقرأ العربية في Excel مباشرة:

```
date,patient,file,examiner,tooth,status,site,pd_mm,recession_mm,cal_mm,bop
2026-11-30,"أحمد, محمد",2026-118,د. سارة,16,present,MB,6,2,8,1
...
2026-11-30,"أحمد, محمد",2026-118,د. سارة,18,missing,,,,,
```

- عمود `status`: `present` أو `implant` أو `missing`.
- صف لكل موقع مسجّل، وصف واحد لكل سن بلا قياسات، فتظهر الأسنان الغائبة والزرعات في الملف.
- التاريخ واسم المريض ورقم الملف والطبيب في كل صف، ليمكن دمج ملفات عدة مرضى في جدول واحد دون خطوة إضافية.

### السجل التراكمي

إذا أردت أن تتجمّع الحالات في ملف واحد بدل ملف لكل زيارة، استخدم زر **السجل**:

- «أضف الزيارة الحالية» يحفظ صفوف هذه الزيارة في سجل داخل المتصفح.
- «تصدير السجل CSV» يُخرج ملفاً واحداً فيه كل الزيارات وترويسة واحدة، جاهزاً للتحليل أو للأرشفة.
- يمكن حذف زيارة واحدة من السطر نفسه (×)، أو حذف السجل كله بتأكيد من خطوتين.
- السجل يُحفظ محلياً مثل بقية البيانات، ويُمسح مع «حذف كل البيانات المحلية».

## كيف يُحسب التصنيف؟

المرحلة من شدة الالتهاب وامتداد فقد العظم، والدرجة من سرعة التقدم — وفق إطار 2017:

| المدخل | الأثر |
| --- | --- |
| أعلى CAL: 1–2 مم | المرحلة I |
| 3–4 مم | المرحلة II |
| ≥5 مم | المرحلة III |
| 1–4 أسنان مفقودة بسبب التهاب دواعم السن | المرحلة III على الأقل |
| 5 أسنان أو أكثر مفقودة | المرحلة IV |
| المرحلة III + حركة ≥II في سنّين أو أكثر | المرحلة IV |
| تفرع من الدرجة II فأعلى أو عمق جيب 6 مم فأكثر | معيار تعقيد للمرحلة III، لا يرفعها إلى IV |
| فقد عظم شعاعي ≥15% / ≥33% | يرفع المرحلة إلى II / III على الأقل |
| نسبة فقد العظم إلى العمر <0.25 | الدرجة A |
| 0.25 – 1.0 | الدرجة B |
| >1.0 | الدرجة C |
| تدخين <10 سجائر/يوم أو HbA1c <7% | الدرجة B على الأقل |
| تدخين ≥10 سجائر/يوم أو HbA1c ≥7% | الدرجة C |
| العمر <18 سنة | لا تُحسب درجة |

كل نتيجة تُعرض مع أسبابها، ويبقى القرار للطبيب. والزرعات لا تدخل في حساب المرحلة، لأن تصنيف 2017 يخص الأسنان الطبيعية.

المرحلة تُقرأ من الأسنان الطبيعية، وتُحفظ مدخلات التصنيف (العمر، نسبة فقد العظم، الأسنان المفقودة، التدخين، السكري) مع الملف، فتعود كما هي بعد إعادة التحميل أو فتح ملف JSON.

## الخصوصية

لا يوجد في الكود أي طلب شبكي: لا خطوط خارجية، لا تحليلات، لا صور بعيدة، لا سيرفر. البيانات تُحفظ في `localStorage` على جهازك فقط، وملفات JSON تبقى عندك. يمكنك التحقق: افتح الصفحة، ثم راقب تبويب Network — لن يخرج طلب واحد.

## التحقق والاختبارات

- المعادلات والمراجع السريرية وحالات عدم التصنيف: [docs/clinical-validation.md](docs/clinical-validation.md)، وتظهر مختصرة داخل التطبيق في «المعادلات والمراجع».
- اختبارات آلية في `tests/run_tests.py` (117 اختباراً) تغطي الحسابات وحدود التصنيف وتصدير/استيراد JSON وCSV وثبات البيانات وحذفها. التشغيل:

```bash
pip install playwright && python3 -m playwright install chromium
python3 tests/run_tests.py
```

إن لم يكن Chromium المرفق مثبتاً، يستخدم الاختبار Chrome الموجود على الجهاز تلقائياً (أو اضبط `OPENPERIO_BROWSER_CHANNEL` / `CHROME_PATH`).

- مسار عمل `Tests` يشغّلها على GitHub Actions مع كل دفعة وطلب دمج.

## الخصوصية والبيانات

- لا طلب شبكي واحد؛ يمكنك التحقق من تبويب Network.
- الملف الناتج (JSON) **غير مشفّر**، ومن يصل إليه يقرأ محتواه.
- التخزين المحلي في المتصفح **ليس نظاماً آمناً للسجلات الطبية**: قد يقرأه أي شخص يستخدم الجهاز، ولا ينتقل بين الأجهزة.
- زر «حذف كل البيانات المحلية» داخل نافذة «الخصوصية والبيانات»، بتأكيد من خطوتين.

## الطباعة

«طباعة / PDF» ينتج صفحتين: المخطط كاملاً على صفحة واحدة أفقية، والتصنيف والملاحظات على الثانية. في نافذة الطباعة اختر A4، أفقي، وهوامش افتراضية.

![معاينة الطباعة](docs/print-preview.png)

## الحالة والخطة

الإصدار الحالي **0.3.0**.

الأداة تعمل وتُستخدم يومياً. المرحلة القادمة:

- الأسنان اللبنية (ترقيم 55–85).
- مؤشر اللويحة ومؤشر النزف المبسّط (PSR).
- تصدير PDF مباشر بلا نافذة طباعة.
- مخططات متعددة لنفس المريض مع مقارنة زمنية.
- ترجمات إضافية (تركية، إسبانية، فرنسية).

## المساهمة

المساهمات مرحّب بها، خصوصاً من أطباء الأسنان في تصحيح المنطق السريري. اقرأ [CONTRIBUTING.md](CONTRIBUTING.md) أولاً. أي تصحيح سريري يُرفق بمرجعه.

## إخلاء المسؤولية

OpenPerio أداة توثيق ومساعدة تعليمية. ليست جهازاً طبياً، ولا تُغني عن الفحص السريري والأشعة، ولا تُستخدم للتشخيص الآلي. الطبيب وحده مسؤول عن القرار العلاجي.

## الترخيص

MIT — استخدمها، عدّلها، وأعد توزيعها بحرية، مع الإشارة إلى الأصل.

---

## English

**OpenPerio is a free, offline periodontal charting web app.** One HTML file, no
build step, no server, no account and no tracking: open it, chart, print or save,
close it. Patient data never leaves the device.

![English interface](docs/screenshot-en.png)

### What it does

- **32 teeth** in FDI notation, six sites each (MB · B · DB / ML · L · DL), both arches.
- **Pocket depth, recession and bleeding on probing** per site, with a three-band
  colour scale (4 mm, 5 mm, ≥6 mm) and one click per bleeding site.
- **Automatic arithmetic**: clinical attachment level (CAL = PD + recession),
  bleeding %, mean pocket depth, site counts at 4 / 5 / 6 mm, deepest pocket and
  worst CAL, always with the tooth and site that produced them.
- **2017 AAP/EFP staging and grading** — Stage I–IV and Grade A–C — with the
  reasoning shown line by line: CAL, radiographic bone loss, teeth lost to
  periodontitis, furcation and mobility, bone-loss/age ratio, smoking and diabetes.
- **Tooth status** present / missing / implant. Marking a tooth missing clears its
  measurements and exports an empty row instead of stale numbers.
- **Record keeping**: clinical summary for the chart, one-file JSON save and load,
  a single CSV export for Excel (UTF-8 with BOM), and an in-browser visit register
  that exports every visit as one file.
- **Print or PDF**: two A4 landscape pages, the chart and then the classification.
- **Arabic and English** interfaces with full RTL support, offline, about 85 KB.

### Quick start

1. Download `index.html` (or clone the repository).
2. Open it in any modern browser — Chrome, Edge, Safari or Firefox.
3. Enter the patient name and date, and start charting.

To share it with a team, put the file on any static host or your intranet.
On a phone, add the page to the home screen and it behaves like an app.

### Classification sources

Every formula and every threshold is documented in
[`docs/clinical-validation.md`](docs/clinical-validation.md) with its reference
(Papapanou et al. 2018; Tonetti et al. 2018), together with the cases the tool
deliberately does not classify. The same summary is available inside the app under
“Formulas and references”.

### Tests

```bash
pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 tests/run_tests.py
```

117 checks run the real app in headless Chromium: staging and grading boundaries,
site counting, missing and implant handling, CSV and JSON round trips,
persistence, printing and the local-data deletion path. CI runs the same suite on
every push and pull request.

### Privacy

No network request is made — the test suite asserts it. The JSON file is **not
encrypted**, and browser local storage is **not** a secure medical record system.
Read `SECURITY.md` before using the tool with real patients.

### Licence and disclaimer

MIT. OpenPerio is a documentation aid, not a medical device: it does not replace
clinical examination, radiographs or the clinician's judgement.
