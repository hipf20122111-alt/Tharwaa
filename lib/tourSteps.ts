// Tharwa Coach — guided product tour content.
// 10 steps mapped to the customer journey:
// awareness → problem → discovery → understanding → action.

export type TourStep = {
  path: string;
  badge: { en: string; ar: string };
  title: { en: string; ar: string };
  body: { en: string; ar: string };
  accent?: "lavender" | "gold" | "emerald" | "navy";
};

export const tourSteps: TourStep[] = [
  {
    path: "/",
    badge: { en: "01 · Welcome", ar: "٠١ · أهلاً" },
    title: {
      en: "I'm your Tharwa Coach",
      ar: "أنا مرشد ثروة",
    },
    body: {
      en: "Give me 90 seconds. I'll show you why Tharwa is built for the family — not the individual — and how that changes everything for a Saudi household.",
      ar: "أعطني ٩٠ ثانية. سأريك لماذا صُمِّمت ثروة للعائلة لا للفرد، وكيف يُغيّر ذلك كل شيء لأي أسرة سعودية.",
    },
    accent: "lavender",
  },
  {
    path: "/",
    badge: { en: "02 · The gap", ar: "٠٢ · الفجوة" },
    title: {
      en: "Saudi families share money. Apps don't.",
      ar: "العائلات السعودية تتشارك المال. التطبيقات لا تفعل.",
    },
    body: {
      en: "Father pays the rent. Mother handles groceries. Kids use parent cards for subscriptions. The maid is paid in cash. No one app sees the whole picture — until Tharwa.",
      ar: "الأب يدفع الإيجار. الأم تدير المشتريات. الأطفال يستخدمون بطاقات الوالدَين للاشتراكات. الخادمة تُدفع نقداً. لا تطبيق واحد يرى الصورة كاملة — حتى ثروة.",
    },
    accent: "navy",
  },
  {
    path: "/wallet",
    badge: { en: "03 · The dashboard", ar: "٠٣ · لوحة العائلة" },
    title: {
      en: "One screen. Every Saudi bank.",
      ar: "شاشة واحدة. كل البنوك السعودية.",
    },
    body: {
      en: "Multi-bank Open Banking aggregation through Neoleap. Each adult keeps individual privacy where it matters. Switch the role above to see what a parent sees vs. what a child sees.",
      ar: "تجميع متعدّد البنوك عبر البنوك المفتوحة من خلال نيوليب. كل بالغ يحافظ على خصوصيته. غيّر الدور أعلاه لتشاهد ما يراه الوالد مقابل ما يراه الطفل.",
    },
    accent: "lavender",
  },
  {
    path: "/wallet",
    badge: { en: "04 · The framework", ar: "٠٤ · إطار العمل" },
    title: {
      en: "Three Buckets. A real personal balance sheet.",
      ar: "ثلاثة دلاء. ميزانية شخصية حقيقية.",
    },
    body: {
      en: "Assets, Liabilities, Expenses — the way a financial advisor thinks. This isn't a budgeting widget. It's the structure your AI Advisor uses to recommend salary allocation.",
      ar: "الأصول، الالتزامات، المصاريف — الطريقة التي يفكّر بها المستشار المالي. هذه ليست أداة ميزانية بسيطة. هذا الإطار يستخدمه المستشار الذكي لاقتراح توزيع الراتب.",
    },
    accent: "gold",
  },
  {
    path: "/wallet",
    badge: { en: "05 · Save together", ar: "٠٥ · ادّخروا معاً" },
    title: {
      en: "Goals as shared sub-wallets",
      ar: "أهداف على شكل محافظ فرعية مشتركة",
    },
    body: {
      en: "Hajj, university tuition, a wedding, an emergency fund. Each goal is its own pot. Invite your spouse, your brother, your father — selectively, by share. The grandparents can contribute to the grandkids' Hajj fund.",
      ar: "الحج، رسوم الجامعة، الزواج، صندوق الطوارئ. كل هدف محفظة فرعية مستقلّة. ادعُ زوجتك، أخاك، والدك — باختيارك وبحصص. يمكن للأجداد المساهمة في صندوق حج الأحفاد.",
    },
    accent: "emerald",
  },
  {
    path: "/junior",
    badge: { en: "06 · Tharwa Junior", ar: "٠٦ · ثروة الصغير" },
    title: {
      en: "Teach your kids how money really works",
      ar: "علّم أطفالك كيف يعمل المال فعلاً",
    },
    body: {
      en: "An AI coach. An animated Avatar that grows as the child saves. Age-banded modules. A virtual Tadawul investment game with real prices. The school curriculum (mandatory since 2023) finally has a home-side delivery.",
      ar: "مدرّب ذكاء اصطناعي. أفاتار متحرّك ينمو كلما ادّخر الطفل. وحدات حسب العمر. لعبة استثمار افتراضية في تداول بأسعار حقيقية. مناهج المدرسة (إلزامية منذ ٢٠٢٣) أخيراً لها توصيل في البيت.",
    },
    accent: "gold",
  },
  {
    path: "/wallet",
    badge: { en: "07 · Smart Zakat", ar: "٠٧ · زكاة ذكية" },
    title: {
      en: "AAOIFI Standard 35 — Saudi-specific",
      ar: "معيار AAOIFI ٣٥ — حصري للسوق السعودي",
    },
    body: {
      en: "Calculates Zakat across shared sub-wallets. Tracks each contributor's hawl independently. Includes a contributor's share of a shared pot in their Zakat base. No competitor — local or global — offers this.",
      ar: "تحسب الزكاة عبر المحافظ الفرعية المشتركة. تتبّع حول كل مساهم باستقلالية. تُدرج حصّة المساهم في الوعاء المشترك ضمن أساس زكاته. لا منافس — محلي أو عالمي — يقدّم هذه الميزة.",
    },
    accent: "lavender",
  },
  {
    path: "/pricing",
    badge: { en: "08 · Pricing", ar: "٠٨ · التسعير" },
    title: {
      en: "Free to start. Honest pricing.",
      ar: "ابدأ مجاناً. تسعير صادق.",
    },
    body: {
      en: "Family at SAR 49/mo (unlimited banks, full Junior, Smart Zakat, unlimited AI Advisor). Family Pro at SAR 99/mo with a dedicated advisor. Annual billing knocks 20% off. No advertising — ever.",
      ar: "العائلة بـ٤٩ ر.س شهرياً (بنوك غير محدودة، الصغير كاملاً، زكاة ذكية، مستشار ذكي بلا حد). العائلة برو بـ٩٩ ر.س شهرياً مع مستشار مخصّص. الفوترة السنوية تُخفّض ٢٠٪. لا إعلانات أبداً.",
    },
    accent: "gold",
  },
  {
    path: "/trust",
    badge: { en: "09 · Trust", ar: "٠٩ · الثقة" },
    title: {
      en: "Architected on the Saudi compliance stack",
      ar: "مصمَّم على منظومة الامتثال السعودية",
    },
    body: {
      en: "PDPL parental-consent flows. SDAIA Children's Data Protection Policy. AAOIFI Standard 35. NCA ECC-1 cybersecurity controls. SAMA Open Banking via Neoleap. Designed in from day one — not bolted on later.",
      ar: "تدفّقات موافقة الوالدَين وفق PDPL. سياسة بيانات الأطفال (سدايا). معيار AAOIFI ٣٥. ضوابط الأمن السيبراني ECC-1 (الهيئة الوطنية). البنوك المفتوحة عبر ساما من خلال نيوليب. بالتصميم من اليوم الأول — ليست إضافة لاحقة.",
    },
    accent: "navy",
  },
  {
    path: "/early-access",
    badge: { en: "10 · Your turn", ar: "١٠ · دورك" },
    title: {
      en: "Be among the first Saudi families",
      ar: "كن من أوّل العائلات السعودية",
    },
    body: {
      en: "Sign up for early access — get 2 months free at launch and a complimentary advisory session. Tell us what matters most to you. We'll email when access opens.",
      ar: "سجّل للوصول المبكر — احصل على شهرين مجاناً عند الإطلاق وجلسة استشارة مجانية. أخبرنا ما الذي يهمّك أكثر. سنرسل لك بريداً عند فتح الوصول.",
    },
    accent: "emerald",
  },
];

export const TOUR_EVENT = "tharwa:start-tour";
export const TOUR_STORAGE_KEY = "tharwa_tour_completed";
