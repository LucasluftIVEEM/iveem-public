// Boletim IVEEM. Cada linha segue a ordem dos idiomas indicada abaixo.
(() => {
  "use strict";
  const locales = "pt-BR pt-PT en-US en-GB es fr zh hi ar bn id ur".split(" ");
  const rows = [
    ["Nº 001 · Por que os choques não atingem todos da mesma forma?", "Nº 001 · Por que os choques não atingem todos da mesma forma?", "No. 001 · Why do economic shocks affect people differently?", "No. 001 · Why do economic shocks affect people differently?", "N.º 001 · ¿Por qué las perturbaciones económicas nos afectan de manera diferente?", "Nº 001 · Pourquoi les chocs économiques ne touchent-ils pas tout le monde de la même façon ?", "第 001 期 · 为什么经济冲击对每个人的影响不同？", "अंक 001 · आर्थिक झटकों का असर सभी पर एक जैसा क्यों नहीं होता?", "العدد 001 · لماذا تختلف آثار الصدمات الاقتصادية من شخص لآخر؟", "সংখ্যা 001 · অর্থনৈতিক ধাক্কা সবার ওপর একই প্রভাব ফেলে না কেন?", "No. 001 · Mengapa dampak guncangan ekonomi berbeda bagi setiap orang?", "شمارہ 001 · معاشی جھٹکے سب کو ایک جیسا متاثر کیوں نہیں کرتے؟"],
    ["28/12/2026 · O IPCA-15 de dezembro, o orçamento de duas famílias e um mapa do emprego formal nos 399 municípios do Paraná em 2023.", "28/12/2026 · O IPCA-15 de dezembro, o orçamento de duas famílias e um mapa do emprego formal nos 399 municípios do Paraná em 2023.", "28/12/2026 · December’s IPCA-15, two household budgets and a map of formal employment in all 399 municipalities of Paraná in 2023.", "28/12/2026 · December’s IPCA-15, two household budgets and a map of formal employment in all 399 municipalities of Paraná in 2023.", "28/12/2026 · El IPCA-15 de diciembre, el presupuesto de dos familias y un mapa del empleo formal en los 399 municipios de Paraná en 2023.", "28/12/2026 · L’IPCA-15 de décembre, le budget de deux ménages et une carte de l’emploi formel dans les 399 communes du Paraná en 2023.", "28/12/2026 · 十二月的 IPCA-15、两个家庭的预算，以及巴拉那州 399 个市镇 2023 年的正规就业地图。", "28/12/2026 · दिसंबर का IPCA-15, दो परिवारों का बजट और 2023 में पराना की सभी 399 नगरपालिकाओं में औपचारिक रोज़गार का नक्शा।", "28/12/2026 · مؤشر IPCA-15 لشهر ديسمبر وميزانيتا أسرتين وخريطة العمل الرسمي في بلديات بارانا البالغ عددها 399 عام 2023.", "28/12/2026 · ডিসেম্বরের IPCA-15, দুটি পরিবারের বাজেট এবং 2023 সালে পারানার 399টি পৌরসভায় আনুষ্ঠানিক কর্মসংস্থানের মানচিত্র।", "28/12/2026 · IPCA-15 bulan Desember, anggaran dua keluarga dan peta pekerjaan formal di 399 munisipalitas Paraná pada 2023.", "28/12/2026 · دسمبر کا IPCA-15، دو گھرانوں کے بجٹ اور 2023 میں پارانا کی تمام 399 بلدیات میں باضابطہ روزگار کا نقشہ۔"],
    ["Ler o boletim", "Ler o boletim", "Read the bulletin", "Read the bulletin", "Leer el boletín", "Lire le bulletin", "阅读周报", "बुलेटिन पढ़ें", "قراءة النشرة", "বুলেটিন পড়ুন", "Baca buletin", "بلیٹن پڑھیں"]
  ];
  const main = window.IVEEM_NATIVE_I18N, extra = window.IVEEM_NATIVE_EXTRA;
  if (!main || !extra) return;
  for (const row of rows) {
    const [key, pt, en] = row;
    main[key] = [en === row[3] ? en : undefined, pt];
    extra[key] = Object.fromEntries(locales.slice(4).map((lang, i) => [lang, row[i + 4]]));
  }
})();
