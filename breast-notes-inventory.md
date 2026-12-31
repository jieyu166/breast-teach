# Breast 文獻與參考書筆記清單

- 來源資料夾：Radiology vault `1. Projects/Breast相關知識/`（含子資料夾，共 249 篇 `.md`）
- 盤點日期：2026-12-31
- 本檔只含中繼資料（檔名、frontmatter `source`、判定結果）；不含筆記內文、影像、影像檔名或任何病人識別資料。

## 納入規則

| 區塊 | 判準 | 篇數 |
|---|---|---|
| A 參考書／教科書 | 頂層筆記，`sourceType: book` | 16 |
| B 期刊文獻 | 頂層筆記，`sourceType: article` 或 `journal`；或 `sourceType` 空白但 `source` 帶 DOI（4 篇） | 55 |
| C 邊界 | `sourceType: web`（Radiopaedia、StatDx、期刊網頁等，8 篇）；另 4 篇人工調整，見下 | 12 |
| 未納入 | 講座、線上課程、交換考、索引與未標來源的筆記（明細見文末） | 166 |
| 合計 | | 249 |

分區以 frontmatter `sourceType` 現值為準，該欄位可能有誤。人工調整只有三處：

- `sourceType: self` 的 3 篇（`Mammo定位.md`、`DBT, mammo比較.md`、`BI-RADS 學習總覽.md`）因 `source` 列有教科書、期刊或講座而放進 C。
- `20240914 What can we expect more from CDK46i in HR+HER2- mBC treatment - L3.md` 的 `sourceType` 是 `article`，但來源是學會講座投影片（同名非 L3 筆記為 `course`），由 B 移到 C。
- `乳專考試/01–08.v4.md` 8 篇的 `sourceType` 是 `book`，但 `source` 是講座投影片與影片，未列入 A。

## 欄位說明

- **source**：frontmatter `source` 原文照錄，多筆以 `<br>` 分隔，未改寫、未補全、未查證書目正確性。
- **L3**：筆記同時有 `Stage 1` 與 `Stage 2` 兩個標題即判為 L3。`F`／`T` 是 `[!figure]`／`[!table-guide]` callout 數。有結構但 `tags` 沒有 `L3` 者另外註明。
- **閱片**：只認標題恰為「閱片」的段落。「佔位」指段落只寫無病例或 N/A；「文字判讀要點」指只有對文獻附圖的判讀說明，沒有嵌入影像。
- **病人資料／嵌入影像**：
  - 文字部分：83 篇全文以樣式比對（身分證字號、病歷號關鍵字、6–10 位數字、NAS 連結）核對所有命中。命中都是書目與研究用編號（DOI、PMID、PMCID、文章編號、NCT 試驗編號、IRB 與經費編號、FDA 文件編號、檔案雜湊、樣本數）或日期，**未發現病人識別文字**。
  - 3 篇含病例影像的筆記，其影像檔名帶 6 位數尾碼；45 處全部符合 YYYYMM 樣式（2010–2023 年的月份），判定為年月。本清單不列影像檔名。
  - 影像部分：依嵌入路徑分類計數（同一張圖重複嵌入只算一次）。病例影像＝放在 `[!case]` callout 內、放在「閱片」段落內，或檔名以 `case` 開頭者；其他貼圖＝來源未標示的示意圖或擷圖。
  - 病例影像、其他貼圖與講座影格（不重複共 125 張）以本機離線 OCR 篩檢 6 位以上數字、日期、身分證樣式（病例影像另加 name／patient 等關鍵字）。有命中者標「OCR 疑似識別樣式」，**尚未人工看圖確認**；沒命中也不代表影像內沒有燒錄資料。中文姓名無法以樣式篩檢，未涵蓋。
  - 教科書截圖與論文附圖未做 OCR。

## A 參考書／教科書（16 篇）

| # | 檔名 | sourceType | source | L3 | 閱片 | 病人資料／嵌入影像 |
|---|---|---|---|---|---|---|
| 1 | `01 Mammography Acquisition - SFM Digital and Tomosynthesis MQSA and CAD.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/01.pdf\|Hendrick RE, Ikeda DM, Miyake KK. Mammography Acquisition. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 1.]] | 是 · F30/T23 | 無 | 文字無；嵌入：教科書截圖 20 |
| 2 | `02 Mammogram Analysis and Interpretation.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/02.pdf\|Ikeda DM, Miyake KK. Mammogram Analysis and Interpretation. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 2.]] | 是 · F53/T19 | 無 | 文字無；嵌入：教科書截圖 37 |
| 3 | `03 Mammographic Analysis of Breast Calcifications.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/03.pdf\|Ikeda DM, Miyake KK. Mammographic Analysis of Breast Calcifications. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 3.]] | 是 · F71/T19 | 無 | 文字無；嵌入：教科書截圖 43 |
| 4 | `04 Mammographic and Ultrasound Analysis of Breast Masses.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/04.pdf\|Miyake KK, Ikeda DM. Mammographic and Ultrasound Analysis of Breast Masses. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 4.]] | 是 · F66/T19 | 無 | 文字無；嵌入：教科書截圖 42 |
| 5 | `05 Breast Ultrasound Principles.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/05.pdf\|Gupta D, Mendelson EB. Breast Ultrasound Principles. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 5.]] | 是 · F79/T2 | 無 | 文字無；嵌入：教科書截圖 46 |
| 6 | `06 Mammographic and Ultrasound-Guided Breast Biopsy.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/06.pdf\|Ikeda DM, Miyake KK. Mammographic and Ultrasound-Guided Breast Biopsy Procedures. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 6.]] | 是 · F26/T15 | 無 | 文字無；嵌入：教科書截圖 23 |
| 7 | `07 MRI of Breast Cancer and MR-Guided Biopsy.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/07.pdf\|Miyake KK, Ikeda DM, Daniel BL. Magnetic Resonance Imaging of Breast Cancer and Magnetic Resonance Imaging-Guided Breast Biopsy. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 7.]] | 是 · F59/T13 | 無 | 文字無；嵌入：教科書截圖 41 |
| 8 | `08 Breast Cancer Treatment-Related Imaging.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/08.pdf\|Horst KC, Miyake KK, Ikeda DM, Dirbas FM. Breast Cancer Treatment-Related Imaging and the Postoperative Breast. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 8.]] | 是 · F35/T4 | 無 | 文字無；嵌入：教科書截圖 25 |
| 9 | `09 Breast Implants and Reconstructed Breast.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/09.pdf\|Miyake KK, Ikeda DM, Nguyen DH, Daniel BL. Breast Implants and the Reconstructed Breast. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 9.]] | 是 · F62/T8 | 無 | 文字無；嵌入：教科書截圖 36 |
| 10 | `10 Clinical Breast Problems and Unusual Conditions.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/10.pdf\|Ikeda DM, Miyake KK. Clinical Breast Problems and Unusual Breast Conditions. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 10.]] | 是 · F67/T6 | 無 | 文字無；嵌入：教科書截圖 37 |
| 11 | `11 FDG PET-CT and Nuclear Medicine for Breast Cancer.md` | book | [[3. Resources/論文s/Books/Breast The Requisites/11.pdf\|Mosci C, Miyake KK, Quon A. 18F-FDG PET/CT and Nuclear Medicine for the Evaluation of Breast Cancer. In: Ikeda DM, Miyake KK. Breast Imaging: The Requisites. 3rd ed. Elsevier; Chapter 11.]] | 是 · F31/T7 | 無 | 文字無；嵌入：教科書截圖 19 |
| 12 | `ACR BI-RADS 乳房MRI Lexicon 及報告系統.md` | book | ACR BI-RADS Atlas（2013） MRI lexicon | 否 | 無 | 無 |
| 13 | `Breast US ACR BI-RADS Lexicon and final assessment.md` | book | ACR BI-RADS Atlas（2013） US lexicon | 否 | 無 | 文字無；嵌入：其他貼圖 17；**OCR 疑似識別樣式 1 張，待人工確認** |
| 14 | `乳房影像學(Book).md` | book | 乳房影像學 | 否 | 無 | 文字無；嵌入：其他貼圖 1 |
| 15 | `乳攝物理.md` | book | Core Radiology, 2nd ed., Physics 章「Mammography X-ray generator and filters」 | 否 | 無 | 文字無；嵌入：其他貼圖 5 |
| 16 | `良性鈣化之判讀.md` | book | ACR BI-RADS Atlas（2013）乳房攝影 lexicon<br>《乳房影像學》（教科書） | 否 | 無 | 文字無；嵌入：其他貼圖 3 |

## B 期刊文獻（55 篇）

| # | 檔名 | sourceType | source | L3 | 閱片 | 病人資料／嵌入影像 |
|---|---|---|---|---|---|---|
| 1 | `2009 AJR Cystic Masses of the Breast.md` | article | Hines N, Slanetz PJ, Eisenberg RL. AJR Am J Roentgenol. 2010;194:W122-W133. doi:10.2214/AJR.09.3688<br>[[3. Resources/論文s/Breast/2009 AJR Cystic Masses of the Breast.pdf\|2009 AJR Cystic Masses of the Breast.pdf]] | 是 · F9/T0 | 文字判讀要點（無影像） | 無 |
| 2 | `2010 RG Ductal Carcinoma in Situ of the Breast - MR Imaging Findings with Histopathologic Correlation.md` | article | Mossa-Basha M, Fundaro GM, Shah BA, Ali S, Pantelic MV. Ductal Carcinoma in Situ of the Breast: MR Imaging Findings with Histopathologic Correlation. RadioGraphics. 2010;30:1673-1687. doi:10.1148/rg.306105510.<br>[[3. Resources/論文s/Breast/2010 RG Ductal Carcinoma in Situ of the Breast - MR Imaging Findings with Histopathologic Correlation.pdf\|原始 PDF]] | 是 · F10/T3 | 文字判讀要點（無影像） | 文字無；嵌入：論文附圖 16 |
| 3 | `2013 RG Echogenic Breast Masses at US - To Biopsy or Not to Biopsy.md` | article | [[2013 RG Echogenic Breast Masses at US - To Biopsy or Not to Biopsy.pdf]] | 是 · F19/T0 | 無 | 無 |
| 4 | `2013 RG Second-Look US - How to Find Breast Lesions with a Suspicious MR Imaging Appearance.md` | article | [[2013 RG Second-Look US - How to Find Breast Lesions with a Suspicious MR Imaging Appearance.pdf]] | 是 · F13/T0 | 佔位（無病例） | 無 |
| 5 | `2016 RG Assessment and Management of Challenging BI-RADS Category 3 Mammographic Lesions.md` | article | Michaels AY, Birdwell RL, Chung CSW, Frost EP, Giess CS. Assessment and Management of Challenging BI-RADS Category 3 Mammographic Lesions. RadioGraphics. 2016;36:1261-1272. doi:10.1148/rg.2016150231.<br>[[2016 RG Assessment and Management of Challenging BI-RADS Category 3 Mammographic Lesions.pdf]] | 是 · F16/T0 | 無 | 無 |
| 6 | `2018 R Grouped Amorphous Calcifications at Mammography Frequently Atypical but Rarely Associated with Aggressive Malignancy - L3.md` | article | Oligane HC, Berg WA, Bandos AI, et al. Radiology. 2018;288:671-679. doi:10.1148/radiol.2018172406<br>[[3. Resources/論文s/Breast/2018 R Grouped Amorphous Calcifications at Mammography Frequently Atypical but Rarely Associated with Aggressive Malignancy.pdf\|2018 R Grouped Amorphous Calcifications at Mammography Frequently Atypical but Rarely Associated with Aggressive Malignancy.pdf]] | 是 · F5/T4 | 文字判讀要點（無影像） | 無 |
| 7 | `2018 R Grouped Amorphous Calcifications 筆記.md` | article | [[2018 R Grouped Amorphous Calcifications at Mammography Frequently Atypical but Rarely Associated with Aggressive Malignancy.pdf]] | 否 | 無 | 無 |
| 8 | `2019 ACR BI-RADS DBT Supplement.md` | article | Lee CH, Destounis SV, Friedewald SM, Newell MS. ACR BI-RADS Atlas - Mammography: Digital Breast Tomosynthesis (DBT) Guidance. American College of Radiology.<br>[[3. Resources/論文s/Breast/2019 ACR BI-RADS DBT Supplement.pdf\|2019 ACR BI-RADS DBT Supplement.pdf]] | 是 · F0/T0 | 文字判讀要點（無影像） | 無 |
| 9 | `2019 R A Deep Learning Mammography-based Model for Improved Breast Cancer Risk Prediction.md` | article | Yala A, Lehman C, Schuster T, Portnoi T, Barzilay R. Radiology. 2019;292:60-66. doi:10.1148/radiol.2019182716<br>[[3. Resources/論文s/Breast/2019 R A Deep Learning Mammography-based Model for Improved Breast Cancer Risk Prediction.pdf\|2019 R A Deep Learning Mammography-based Model for Improved Breast Cancer Risk Prediction.pdf]] | 是 · F5/T0 | 文字判讀要點（無影像） | 無 |
| 10 | `2019 R Breast MRI State of the Art.md` | article | [[3. Resources/論文s/Breast/2019 R Breast MRI State of the Art.pdf\|PDF]] | 是 · F0/T0 | 無 | 無 |
| 11 | `2019 R Digital Breast Tomosynthesis - Concepts and Clinical Practice - L3.md` | article | Chong A, Weinstein SP, McDonald ES, Conant EF. Radiology. 2019. doi:10.1148/radiol.2019180760.<br>[[3. Resources/論文s/Breast/2019 R Digital Breast Tomosynthesis - Concepts and Clinical Practice.pdf\|2019 R Digital Breast Tomosynthesis - Concepts and Clinical Practice.pdf]] | 是 · F5/T2 | 文字判讀要點（無影像） | 無 |
| 12 | `2019 R Digital Breast Tomosynthesis - Concepts and Clinical Practice 筆記.md` | article | [[2019 R Digital Breast Tomosynthesis - Concepts and Clinical Practice.pdf]] | 否 | 無 | 文字無；嵌入：其他貼圖 1；**OCR 疑似識別樣式 1 張，待人工確認** |
| 13 | `2019 RG Calcifications at Digital Breast Tomosynthesis Imaging Features and Biopsy Techniques.md` | article | Horvat JV, Keating DM, Rodrigues-Duarte H, Morris EA, Mango VL. Calcifications at Digital Breast Tomosynthesis: Imaging Features and Biopsy Techniques. RadioGraphics. 2019;39:307-318. doi:10.1148/rg.2019180124.<br>[[2019 RG Calcifications at Digital Breast Tomosynthesis Imaging Features and Biopsy Techniques.pdf]] | 是 · F9/T3 | 無 | 無 |
| 14 | `2019 RG Digital Breast Tomosynthesis - Physics, Artifacts, and Quality Control Considerations.md` | article | [[2019 RG Digital Breast Tomosynthesis - Physics, Artifacts, and Quality Control Considerations.pdf]] | 是 · F15/T0 | 佔位（無病例） | 無 |
| 15 | `2020 RG Nonmass Findings at Breast US - Definition, Classifications, and Differential Diagnosis.md` | article | [[2020 RG Nonmass Findings at Breast US - Definition, Classifications, and Differential Diagnosis.pdf]] | 是 · F16/T0 | 佔位（無病例） | 文字無；嵌入：論文附圖 8 |
| 16 | `2021 RG Breast MRI for Evaluation of Response to Neoadjuvant Therapy.md` | article | [[2021 RG Breast MRI for Evaluation of Response to Neoadjuvant Therapy.pdf]] | 是 · F14/T0 | 佔位（無病例） | 文字無；嵌入：論文附圖 7 |
| 17 | `2021 RG Palpable Lumps after Mastectomy - Radiologic-Pathologic Review of Benign and Malignant Masses.md` | article | [[2021 RG Palpable Lumps after Mastectomy - Radiologic-Pathologic Review of Benign and Malignant Masses.pdf]] | 是 · F22/T1 | 無 | 無 |
| 18 | `2022 RG MRI for Evaluation of Complications of Breast Augmentation.md` | article | [[2022 RG MRI for Evaluation of Complications of Breast Augmentation.pdf]] | 是 · F27/T3 | 無 | 無 |
| 19 | `2024 RG Nipple aleolar complex.md` | article | Guirguis MS, Arribas EM, Kapoor MM, et al. Multimodality Imaging of Benign and Malignant Diseases of the Nipple-Areolar Complex. RadioGraphics. 2024;44(4):e230113. doi:10.1148/rg.230113 | 否 | 無 | 無 |
| 20 | `2025 RG Advancements in Detection and Management of DCIS - L3.md` | article | Tucunduva TCM, Zanetta VC, Chala LF, et al. Advancements in Detection and Management of Ductal Carcinoma in Situ. RadioGraphics. 2025;45:e240174. doi:10.1148/rg.240174.<br>[[2025 RG Advancements in Detection and Management of DCIS.pdf]] | 是 · F18/T1 | 無 | 無 |
| 21 | `2025 RG Advancements in Detection and Management of Ductal Carcinoma in Situ  筆記.md` | article | [[2025 RG Advancements in Detection and Management of DCIS.pdf]] | 否 | 無 | 文字無；嵌入：其他貼圖 4 |
| 22 | `2026 R Added Value of Preoperative Contrast Enhanced Mammography in Staging of Malignant Breast Lesions PROCEM A Randomized Controlled Trial.md` | journal | Gardfjell A, Rydén L, Niméus E, Zackrisson S, Åhsberg K. Added Value of Preoperative Contrast Enhanced Mammography in Staging of Malignant Breast Lesions (PROCEM): A Randomized Controlled Trial. Radiology. 2026;321(2):e260857. DOI: 10.1148/radiol.260857. | 是 · F1/T1 | 文字判讀要點（無影像） | 無 |
| 23 | `2026 R Better Imaging Better Outcomes PROCEM Follows in the Footsteps of COMICE.md` | journal | Mesurolle B, El Khoury M. Better Imaging, Better Outcomes? PROCEM Follows in the Footsteps of COMICE. Radiology. 2026;321(2):e263014. DOI: 10.1148/radiol.263014. | 是 · F0/T0 | 佔位（無病例） | 無 |
| 24 | `2026 R Beyond Photon-counting CT Multienergy CT across the Breast Cancer Pathway.md` | article | Meeuwis C and Dorrius MD. Beyond Photon-counting CT: Multienergy CT across the Breast Cancer Pathway. Radiology 2026;320(3):e262427. DOI 10.1148/radiol.262427<br>[[2026 R Beyond Photon-counting CT Multienergy CT across the Breast Cancer Pathway.pdf\|2026 R Beyond Photon-counting CT Multienergy CT across the Breast Cancer Pathway]] | 是 · F0/T3 | 佔位（無病例） | 無 |
| 25 | `2026 R Beyond the First Screen Building the Case for Contrast-enhanced Mammography as a Sustainable Screening Strategy.md` | article | Freitas VA. Radiology. 2026;320(1):e261896. doi:10.1148/radiol.261896 | 是 · F1/T0 | 無 | 無 |
| 26 | `2026 R Black-White Racial Differences at Breast MRI.md` | （空） | Radiology 2026;320(3):e260622. doi:10.1148/radiol.260622<br>2026 R Black-White Racial Differences at Breast MRI.pdf | 是 · F0/T0 | 無 | 無 |
| 27 | `2026 R Contrast-enhanced Mammography for Breast Cancer Screening in Women at Increased Risk Comparison of Prevalence and Incidence Screens.md` | article | Lee CH, et al. Radiology. 2026;320(1):e252433. doi:10.1148/radiol.252433 | 是 · F5/T4 | 無 | 無 |
| 28 | `2026 R DBT-DINO Toward Foundation Model–Based Analysis of Digital Breast Tomosynthesis.md` | article | Dorfner FJ, Dorster MA, Connolly R, et al. DBT-DINO: Toward Foundation Model–Based Analysis of Digital Breast Tomosynthesis. Radiology. 2026;320(2):e254034. doi:10.1148/radiol.254034 | 是 · F6/T1 | 無 | 無 |
| 29 | `2026 R Digital Breast Tomosynthesis and High-Risk Lesions.md` | article | Hooley R. Radiology. 2026;321(2):e263046. doi:10.1148/radiol.263046<br>https://pubs.rsna.org/doi/full/10.1148/radiol.263046 | 是（有 Stage 1/2 結構，無 L3 tag） · F0/T0 | 佔位（無病例） | 無 |
| 30 | `2026 R Foundation Models Meet Digital Breast Tomosynthesis.md` | article | Wu S. Foundation Models Meet Digital Breast Tomosynthesis. Radiology. 2026;320(2):261974. doi:10.1148/radiol.261974 | 是 · F0/T0 | 無 | 無 |
| 31 | `2026 R Glandular Tissue Component at Preoperative Breast US and Recurrence Risk in Invasive Breast Cancer.md` | journal | Deng T, Moon WK, Yan C, et al. Glandular Tissue Component at Preoperative Breast US and Recurrence Risk in Invasive Breast Cancer. Radiology. 2026;321(2):e260681. DOI: 10.1148/radiol.260681.<br>[[2026 R Glandular Tissue Component at Preoperative Breast US and Recurrence Risk in Invasive Breast Cancer.pdf]] | 是 · F5/T4 | 文字判讀要點（無影像） | 無 |
| 32 | `2026 R PCCT Pretreatment Breast Cancer.md` | （空） | Radiology 2026;320(3):e253531. doi:10.1148/radiol.253531<br>2026 R Performance of Photon-counting CT for Assessing Pretreatment Breast Cancer Comparison with Mammography, MRI, and 18F-FDG PET CT.pdf | 是 · F3/T1 | 無 | 無 |
| 33 | `2026 R Supplemental Breast Cancer Screening with Contrast-enhanced Mammography or Abbreviated MRI for Extremely Dense Breasts The DENSE-2 Trial.md` | journal | van Grinsven et al. Radiology. 2026;321:e260333<br>[[3. Resources/論文s/Breast/2026 R Supplemental Breast Cancer Screening with Contrast-enhanced Mammography or Abbreviated MRI for Extremely Dense Breasts The DENSE-2 Trial.pdf\|DENSE-2 Trial PDF]] | 是 · F2/T2 | 佔位（無病例） | 無 |
| 34 | `2026 R Temporal Trends in High-Risk Benign Breast Disease Detection at Screening Mammography Results from the Breast Cancer Surveillance Consortium.md` | article | Sprague BL et al. Radiology. 2026;321(2):e260889. doi:10.1148/radiol.260889<br>https://pubs.rsna.org/doi/full/10.1148/radiol.260889 | 是（有 Stage 1/2 結構，無 L3 tag） · F4/T3 | 佔位（無病例） | 無 |
| 35 | `2026 R The Next Step in Supplemental Screening for Extremely Dense Breasts.md` | journal | Bahl. Radiology. 2026;321:e262635<br>[[3. Resources/論文s/Breast/2026 R The Next Step in Supplemental Screening for Extremely Dense Breasts.pdf\|The Next Step in Supplemental Screening PDF]] | 是 · F0/T0 | 佔位（無病例） | 無 |
| 36 | `2026 RG Beyond Metastatic Lymphadenopathy in Breast Cancer Approach to Axillary Masses.md` | journal | Arribas EM et al. Beyond Metastatic Lymphadenopathy in Breast Cancer: Approach to Axillary Masses. RadioGraphics. 2026;46(12):e250130.<br>[[3. Resources/論文s/RSNA Inbox/2026 RG Beyond Metastatic Lymphadenopathy in Breast Cancer Approach to Axillary Masses.pdf\|來源 PDF]] | 是 · F23/T1 | 文字判讀要點（無影像） | 無 |
| 37 | `2026 RG Beyond Physical Displacement Standardization of Breast Biopsy Markers Multimodal Stratification and Academic Training Challenges.md` | journal | Muñoz Gómez Y. Beyond Physical Displacement: Standardization of Breast Biopsy Markers, Multimodal Stratification, and Academic Training Challenges. RadioGraphics. 2026;46(12). DOI: 10.1148/rg.260216.<br>[[2026 RG Beyond Physical Displacement Standardization of Breast Biopsy Markers, Multimodal Stratification, and Academic Training Challenges.pdf]] | 是 · F0/T1 | 佔位（無病例） | 無 |
| 38 | `2026 RG Breast Cancer Screening in Pregnant and Lactating Patients.md` | （空） | Fazeli S, et al. RadioGraphics 2026;46(10):e260005. doi:10.1148/rg.260005 | 是 · F1/T1 | 無 | 無 |
| 39 | `2026 RG From Pain to Precision Optimizing Imaging Evaluation for Breast Discomfort.md` | article | Naamo ST et al. From Pain to Precision: Optimizing Imaging Evaluation for Breast Discomfort. RadioGraphics. 2027;47(1). doi:10.1148/rg.260019（2026-12-10 線上刊出）<br>https://pubs.rsna.org/doi/full/10.1148/rg.260019 | 是（有 Stage 1/2 結構，無 L3 tag） · F16/T5 | 佔位（無病例） | 無 |
| 40 | `2026 RG Invited Commentary Breast Cancer Cryoablation Ready for Prime Time.md` | article | Mitchum A, Ward RC. Invited Commentary: Breast Cancer Cryoablation: Ready for Prime Time. RadioGraphics. 2026;46(12). doi:10.1148/rg.260190<br>https://pubs.rsna.org/doi/full/10.1148/rg.260190 | 是（有 Stage 1/2 結構，無 L3 tag） · F0/T0 | 佔位（無病例） | 無 |
| 41 | `2026 RG Invited Commentary Importance of Breast Cancer Screening in Pregnant and Lactating Patients.md` | （空） | RadioGraphics 2026;46(10):e260181. doi:10.1148/rg.260181<br>2026 RG Invited Commentary Importance of Breast Cancer Screening in Pregnant and Lactating Patients.pdf | 是 · F0/T0 | 無 | 無 |
| 42 | `2026 RG Radiologic-Dermatologic Atlas of Commonly Encountered Skin Abnormalities for the Breast Radiologist.md` | article | Lowell DA, Breit SR, Parrish KM, et al. RadioGraphics. 2026;46(8):e250189. doi:10.1148/rg.250189<br>3. Resources/論文s/Breast/2026 RG Radiologic-Dermatologic Atlas of Commonly Encountered Skin Abnormalities for the Breast Radiologist.pdf | 是 · F4/T1 | 無 | 無 |
| 43 | `2026 RG Role of Cryoablation in Breast Cancer Current Evidence, Clinical Applications, and Future Directions.md` | article | Garrett HV et al. Role of Cryoablation in Breast Cancer: Current Evidence, Clinical Applications, and Future Directions. RadioGraphics. 2026;46(12):e260039. doi:10.1148/rg.260039<br>https://pubs.rsna.org/doi/full/10.1148/rg.260039 | 是（有 Stage 1/2 結構，無 L3 tag） · F16/T4 | 佔位（無病例） | 無 |
| 44 | `2026 RG Selection of Breast Biopsy Markers Effect on Breast Imaging Procedures Follow-up and Costs.md` | article | Moseley et al. RadioGraphics. 2026;46(9):e250151. DOI:10.1148/rg.250151 | 是 · F9/T1 | 文字判讀要點（無影像） | 無 |
| 45 | `BI-RADS - Asymmetry.md` | article | Giess CS, Chesebro AL, Chikarmane SA. Ultrasound Features of Mammographic Developing Asymmetries and Correlation With Histopathologic Findings. AJR Am J Roentgenol. 2018;210(1):W29-W38. doi:10.2214/AJR.17.18223（僅支撐 developing asymmetry 的超音波特徵段落）<br>姚敏思醫師「Asymmetries 之判讀與處置建議」院內課程<br>陳詩華醫師「乳攝後局部不對稱及扭曲之對應乳房超音波及處理對策」院內課程 | 否 | 無 | 無 |
| 46 | `BRCA Gene.md` | article | Lee MV, Katabathina VS, Bowerson ML, et al. BRCA-associated Cancers: Role of Imaging in Screening, Diagnosis, and Management. RadioGraphics. 2017;37(4):1005-1023. doi:10.1148/rg.2017160144 | 否 | 無 | 無 |
| 47 | `Breast MRI.md` | article | Core Radiology, 2019 R Breast MRI State of the Art | 否 | 無 | 文字無；嵌入：其他貼圖 5 |
| 48 | `Breast US glandular tissue component (GTC).md` | article | Lee SH, et al. Glandular Tissue Component and Breast Cancer Risk in Mammographically Dense Breasts at Screening Breast US. Radiology 2021;301(1):57-65<br>Lee SH, Moon WK. Glandular Tissue Component on Breast Ultrasound in Dense Breasts: A New Imaging Biomarker for Breast Cancer Risk. Korean J Radiol 2022;23(6):574-580<br>Song H, et al. BI-RADS v2025 for breast ultrasound: key updates and Asian perspectives. Ultrasonography 2026;45(4):311-324<br>Chang JM, et al. Breast Imaging Reporting and Data System v2025: Key Updates in US. J Korean Soc Radiol 2026;87(3):460-472 | 否 | 佔位（無病例） | 文字無；嵌入：其他貼圖 2、講座影格 1 |
| 49 | `DBT 假影與判讀陷阱.md` | article | Tirada N, Li G, Dreizin D, Robinson L, Khorjekar G, Dromi S, Ernst T. Digital Breast Tomosynthesis: Physics, Artifacts, and Quality Control Considerations. RadioGraphics 2019;39(2):413-426. DOI 10.1148/rg.2019180046<br>Chong A, Weinstein SP, McDonald ES, Conant EF. Digital Breast Tomosynthesis: Concepts and Clinical Practice. Radiology 2019;292(1):1-14. DOI 10.1148/radiol.2019180760<br>Horvat JV, Keating DM, Rodrigues-Duarte H, Morris EA, Mango VL. Calcifications at Digital Breast Tomosynthesis: Imaging Features and Biopsy Techniques. RadioGraphics 2019;39(2):307-318. DOI 10.1148/rg.2019180124<br>Lee CH, Destounis SV, Friedewald SM, Newell MS. ACR BI-RADS Atlas - Mammography: Digital Breast Tomosynthesis (DBT) Guidance, a supplement to ACR BI-RADS Mammography 2013. American College of Radiology（PDF 未印發布年，vault 檔名標 2019）<br>Zuckerman SP, Maidment ADA, Weinstein SP, McDonald ES, Conant EF. Imaging With Synthesized 2D Mammography: Differences, Advantages, and Pitfalls Compared With Digital Mammography. AJR 2017;209(1):222-229. DOI 10.2214/AJR.16.17476<br>Ratanaprasatporn L, Chikarmane SA, Giess CS. Strengths and Weaknesses of Synthetic Mammography in Screening. RadioGraphics 2017;37(7):1913-1927. DOI 10.1148/rg.2017170032<br>Hooley RJ, Winkler NS. Tomosynthesis. STATdx (Elsevier), last updated 06/08/2026<br>Berg WA, Andre MP. Artifacts: Mammography and Tomosynthesis. STATdx (Elsevier), last updated 04/24/2019<br>Pacifici S, Campos A, Murphy A, et al. Digital breast tomosynthesis. Radiopaedia rID 15235, DOI 10.53347/rID-15235, last revised 22 Sep 2025<br>Lai YC, Ray KM, Mainprize JG, Kelil T, Joe BN. Digital Breast Tomosynthesis: Technique and Common Artifacts. J Breast Imaging 2020;2(6):615-628. DOI 10.1093/jbi/wbaa086（僅讀摘要）<br>Winter AM, Moy L, Gao Y, Bennett DL. Comparison of Narrow-angle and Wide-angle Digital Breast Tomosynthesis Systems in Clinical Practice. J Breast Imaging 2021;3(2):240-255. DOI 10.1093/jbi/wbaa114（僅讀摘要） | 否 | 文字判讀要點（無影像） | 無 |
| 50 | `DCIS.md` | article | 20210911原位癌在核磁共振及乳超的特徵 乳e學院/乳房醫學會<br>Ultrasound in Med and Biol 2017; 43(5): 918-925. | 否 | 無 | 文字無；嵌入：其他貼圖 5 |
| 51 | `Implant 影像.md` | article | https://pubs.rsna.org/doi/full/10.1148/rg.2017170025 | 否 | **有**（嵌入影像 8 張）；frontmatter 有 `閱片` 鍵 | **含病例影像**；嵌入：病例影像 8、其他貼圖 7；**OCR 疑似識別樣式 2 張，待人工確認** |
| 52 | `Managing Bleeding Risks and Complications of Imaging-guided Breast Biopsy A Primer for Radiologists.md` | article | RadioGraphics 2026: Managing Bleeding Risks and Complications of Imaging-guided Breast Biopsy | 是 · F0/T0 | 佔位（無病例） | 無 |
| 53 | `neoadj paper 2.md` | article | Bae SJ, Ahn SG, Park EJ, et al. Resolution of Nonmass Enhancement Extension to the Nipple at Breast MRI after Neoadjuvant Chemotherapy: Pathologic Response and Feasibility for Nipple-sparing Mastectomy. Radiology. 2023;307(2):e221777. doi:10.1148/radiol.221777 | 否 | 無 | 無 |
| 54 | `neoadj paper 3.md` | article | Fowler AM, Mankoff DA, Joe BN. Imaging Neoadjuvant Therapy Response in Breast Cancer. Radiology. 2017;285(2):358-375. doi:10.1148/radiol.2017170180 | 否 | 無 | 無 |
| 55 | `如何以超音波偵測出 MRI 發現之病症.md` | article | Demartini WB, Eby PR, Peacock S, Lehman CD. Utility of targeted sonography for breast lesions that were suspicious on MRI. AJR Am J Roentgenol. 2009;192(4):1128-1134. doi:10.2214/AJR.07.3987<br>Meissnitzer M, Dershaw DD, Lee CH, Morris EA. Targeted ultrasound of the breast in women with abnormal MRI findings for whom biopsy has been recommended. AJR Am J Roentgenol. 2009;193(4):1025-1029. doi:10.2214/AJR.09.2480<br>Abe H, Schmidt RA, Shah RN, et al. MR-directed ("second-look") ultrasound examination for breast lesions detected initially on MRI. AJR Am J Roentgenol. 2010;194(2):370-377. doi:10.2214/AJR.09.2707 | 否 | 無 | 文字無；嵌入：其他貼圖 5 |

## C 邊界（12 篇）

來源是網頁、混合來源或講座投影片，不是單一文獻或教科書章節的整理。

| # | 檔名 | sourceType | source | L3 | 閱片 | 病人資料／嵌入影像 |
|---|---|---|---|---|---|---|
| 1 | `20240914 What can we expect more from CDK46i in HR+HER2- mBC treatment - L3.md` | article | [[20240914 What can we expect more from CDK46i in HR+HER2- mBC treatment.pdf]] | 是 · F5/T0 | 文字判讀要點（無影像） | 無 |
| 2 | `BI-RADS 學習總覽.md` | self | ACR BI-RADS | 否 | 無 | 無 |
| 3 | `Breast lymphoma.md` | web | Radiopaedia — Breast lymphoma（https://radiopaedia.org/articles/breast-lymphoma） | 否 | 無 | 無 |
| 4 | `DBT, mammo比較.md` | self | 2019-4-20 陳勁宇, 2020-8-29 陳若瑀, J Am Coll Radiol 2023 | 否 | 無 | 文字無；嵌入：其他貼圖 1 |
| 5 | `Diabetic mastopathy.md` | web | https://radiopaedia.org/articles/diabetic-mastopathy | 否 | **有**（嵌入影像 1 張）；frontmatter 有 `閱片` 鍵 | **含病例影像**；嵌入：病例影像 1 |
| 6 | `Digital Breast Tomosynthesis -  Technique and Common Artifacts.md` | web | [Digital Breast Tomosynthesis - Technique and Common Artifacts](https://academic.oup.com/jbi/article/2/6/615/5952162), [Comparison of Narrow-angle and Wide-angle Digital Breast Tomosynthesis Systems in Clinical Practice](https://academic.oup.com/jbi/article/3/2/240/6144971) | 否 | 無 | 文字無；嵌入：其他貼圖 9 |
| 7 | `Fibroadenoma.md` | web | 乳房影像學, Radiopaedia | 否 | 無 | 文字無；嵌入：其他貼圖 1 |
| 8 | `invasive Lobular carcinoma.md` | web | StatDx: Invasive Lobular Carcinoma, Classic | 否 | 無 | 無 |
| 9 | `Mammo定位.md` | self | Core Radiology 2nd, Crack the Core | 否 | **有**（嵌入影像 40 張）；frontmatter 有 `閱片` 鍵 | **含病例影像**；嵌入：病例影像 40、其他貼圖 6；**OCR 疑似識別樣式 1 張，待人工確認** |
| 10 | `PASH.md` | web | 2013 RG Echogenic Breast Masses at US, Core Radiology | 否 | 無 | 無 |
| 11 | `Phyllodes tumor.md` | web | Radiopaedia, AJR 2018, StatDx | 否 | 無 | 無 |
| 12 | `Sclerosing adenosis.md` | web | 20171022 于承平, 嘉長醫院, Radiopaedia | 否 | 無 | **含病例影像**；嵌入：病例影像 3 |

## 小計

- L3：53 篇（其中 5 篇有結構但無 L3 tag）；非 L3：30 篇
- 閱片段落有嵌入影像：3 篇
- 含病例影像：4 篇
- OCR 疑似識別樣式待確認：4 篇

## 未納入明細

以下未列逐篇清單，也未評估閱片或病人資料。

| 類別 | 篇數 | 說明 |
|---|---|---|
| 課程子資料夾 | 69 | 113乳篩疑異課程(5)（6）、113乳篩疑異課程(6)（6）、11507乳篩疑異課程(二)（10）、11508乳篩疑異課程(三)（10）、2024乳房醫學線上研討會(3)（6）、2026乳房醫學研討會(2)（9）、2026乳房醫學線上研討會(1)（10）、2026乳房醫學線上研討會(3)（12） |
| 乳專考試 | 17 | 乳房外科系列講座：`01–08.v4.md`（8）、`01–08.L3.md`（8，講座的 L3 稿）、另 1 篇。`.v4` 8 篇的 `sourceType` 標為 `book`，但 `source` 是講座投影片與影片，判定為講座，未列入 A。 |
| 頂層講座筆記 | 39 | `sourceType`: lecture |
| 頂層線上課程／研習筆記 | 10 | `sourceType`: course |
| 交換考與試題 | 6 | `sourceType`: exam |
| 自動生成的索引頁 | 1 | `sourceType`: self |
| `sourceType` 空白且 `source` 無 DOI：索引頁、總覽、病例討論、未標來源或只標課程名的筆記 | 24 | `sourceType`: （空） |
| 合計 | 166 | |

### 可能相關但未納入

這 4 篇依上述規則未納入，但內容引用了文獻或指引，是否算文獻筆記需人工判斷：

- `20200905 核磁共振造影於篩檢及診斷的功能.md`：無 `source`，內文腳註有期刊 DOI。
- `breast sarcoidosis.md`：無 `source`，內文腳註有期刊 DOI。
- `Part 2 US evaluation of axilla.md`：`sourceType: course`，`source` 列 RSNA、MD Anderson、NCCN Guidelines。
- `USPSTF 2025 乳癌篩檢更新與台灣新政策.md`：`sourceType: course`，內文有期刊 DOI。
