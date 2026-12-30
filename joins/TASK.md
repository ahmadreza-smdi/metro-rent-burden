# Report request

Use only the two supplied CSVs. The tables are `metros(cbsa, metro, units)` and `areas(cbsa, hud_area)`. The codes are text. The units are whole-number estimates. The metro code is unique in the first table. The area code is unique in the second.

Return each metro that has at least one matching area and its estimated units. Give the total for those metros. Provide the SQL and the supporting rows as a CSV with the exact header `cbsa,units`. Keep the total outside the CSV. Use each qualifying metro once and preserve all five digits of its code. Explain how your query handles two areas in one metro, a metro with no matching area and two metros with identical estimates.

## فارسی

فقط از دو فایل داده استفاده کنید. در جدول اول شناسهٔ کلان‌شهر و در جدول دوم کد ناحیه یکتاست. کدها متنی هستند. هر کلان‌شهری را که دست‌کم یک ناحیهٔ متناظر دارد، همراه با تعداد برآوردی واحدهایش برگردانید. جمع کل این واحدها را هم حساب کنید.

دستور SQL و یک فایل CSV با سرستون دقیق `cbsa,units` ارائه کنید. هر کلان‌شهر واجد شرایط فقط یک ردیف با شناسهٔ پنج‌رقمی داشته باشد. جمع کل را جدا از فایل بنویسید. توضیح دهید با دو ناحیه در یک کلان‌شهر، کلان‌شهری بدون ناحیهٔ متناظر و دو کلان‌شهر با تعداد واحد یکسان چه می‌کنید.

## العربية

استخدم ملفي البيانات فقط. رمز المنطقة الحضرية فريد في الجدول الأول ورمز النطاق فريد في الثاني. تعامل مع الرموز كنصوص. أعد كل منطقة حضرية لها نطاق مطابق واحد على الأقل مع العدد التقديري لوحداتها، واحسب المجموع الكلي لهذه الوحدات.

قدّم استعلام SQL وملف CSV بعنوان العمودين `cbsa,units` بالضبط. خصص صفا واحدا لكل منطقة مؤهلة واحتفظ بالأرقام الخمسة لرمزها. اكتب المجموع خارج الملف. اشرح كيف تتعامل مع نطاقين في منطقة واحدة، ومنطقة بلا نطاق مطابق، ومنطقتين لهما عدد وحدات متساو.
