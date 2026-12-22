# PostgreSQL schema (مؤجل)

لم يُنفَّذ في الوحدة 2. الترحيل إلى PostgreSQL/Supabase يتطلب:
1. نسخة SQL منفصلة (JSONB, SERIAL/IDENTITY, TIMESTAMPTZ).
2. Triggers بصياغة PL/pgSQL (لا SQLite).
3. تعديل `dialect.py` و`migrations.py` لاختيار المجلد الصحيح.
4. اختبار ترحيل حقيقي (غير ممكن محليًا بدون خادم).

لن نَدّعي أن "تغيير Connection String يكفي".
