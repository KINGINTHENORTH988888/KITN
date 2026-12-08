const COPY = {
  fr: {
    eyebrow: "KITN · ESPACE PÉDAGOGIQUE",
    title: "Apprendre, s’entraîner, progresser.",
    intro: "KITN Academy rassemble les concours, les cours, les QCM interactifs et les évaluations pédagogiques publiés au fil du temps. Chaque contenu est préparé et intégré éditorialement dans KITN.",
    note: "Un espace indépendant, alimenté progressivement.",
    sections: [
      { number: "01", id: "competitions", title: "Concours", description: "Dossiers de concours, conditions, épreuves, sujets et repères utiles pour comprendre chaque sélection." },
      { number: "02", id: "courses", title: "Cours & fiches", description: "Cours structurés, chapitres, notions essentielles et supports de révision." },
      { number: "03", id: "quizzes", title: "QCM interactifs", description: "Questions à choix multiples, réponses expliquées et correction immédiate." },
      { number: "04", id: "exams", title: "Examens blancs", description: "Épreuves d’entraînement avec consignes, durée, notation et bilan des résultats." }
    ],
    empty: "Les contenus de cette rubrique seront ajoutés progressivement.",
    distinction: "Les sujets et documents officiels seront clairement distingués des contenus pédagogiques conçus par KITN."
  },
  ar: {
    eyebrow: "KITN · الفضاء التعليمي",
    title: "تعلّم، تدرّب، وتقدّم.",
    intro: "تجمع أكاديمية KITN المباريات والدروس والاختبارات التفاعلية والتقييمات التعليمية التي ستُنشر تدريجياً. يُحضّر كل محتوى ويُدمج تحريرياً داخل KITN.",
    note: "فضاء مستقل تتم تغذيته بالمحتوى تدريجياً.",
    sections: [
      { number: "01", id: "competitions", title: "المباريات", description: "ملفات المباريات وشروطها واختباراتها ومواضيعها والمعطيات المفيدة لفهم كل عملية انتقاء." },
      { number: "02", id: "courses", title: "الدروس والملخصات", description: "دروس منظمة وفصول ومفاهيم أساسية وموارد للمراجعة." },
      { number: "03", id: "quizzes", title: "اختبارات تفاعلية", description: "أسئلة متعددة الاختيارات مع إجابات مشروحة وتصحيح فوري." },
      { number: "04", id: "exams", title: "امتحانات تجريبية", description: "اختبارات تدريبية بتعليمات ومدة محددة وتنقيط وحصيلة للنتائج." }
    ],
    empty: "سيتم إضافة محتويات هذا القسم تدريجياً.",
    distinction: "سيتم التمييز بوضوح بين المواضيع والوثائق الرسمية والمحتويات التعليمية التي تعدّها KITN."
  }
};

export function renderAcademyPage(language = "fr") {
  const copy = COPY[language === "ar" ? "ar" : "fr"];
  return `
    <section class="academy-page" aria-labelledby="academy-title">
      <header class="academy-intro">
        <span class="academy-eyebrow">${copy.eyebrow}</span>
        <h1 id="academy-title">${copy.title}</h1>
        <p class="academy-lead">${copy.intro}</p>
        <p class="academy-note"><span aria-hidden="true">✦</span> ${copy.note}</p>
      </header>
      <div class="academy-section-list">
        ${copy.sections.map((section) => `
          <article class="academy-section" id="academy-${section.id}">
            <span class="academy-section-number">${section.number}</span>
            <div class="academy-section-copy">
              <h2>${section.title}</h2>
              <p>${section.description}</p>
              <span class="academy-empty">${copy.empty}</span>
            </div>
            <span class="academy-section-mark" aria-hidden="true">↗</span>
          </article>
        `).join("")}
      </div>
      <aside class="academy-editorial-note">
        <span class="academy-editorial-label">${language === "ar" ? "ملاحظة تحريرية" : "REPÈRE ÉDITORIAL"}</span>
        <p>${copy.distinction}</p>
      </aside>
    </section>
  `;
}
