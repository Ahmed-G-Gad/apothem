// The landing page under a language prefix.

import Link from 'next/link';
import { notFound } from 'next/navigation';
import { ArrowRight, BookOpen } from 'lucide-react';
import type { Metadata } from 'next';
import pkg from '@/package.json';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { AnimatedMark } from '@/components/animated-mark';
import { LandingNav } from '@/components/landing-nav';
import { LandingFooter } from '@/components/landing-footer';
import { buildAlternates } from '@/lib/hreflang';
import {
  ROUTED_NON_DEFAULT_LOCALES,
  COHORT_LOCALES,
} from '@/lib/i18n';

// Localized landing surface for non-default routed locales. The rich English
// landing page (app/page.tsx) is a bespoke marketing surface; each locale gets
// a concise localized entry card that routes into that locale's documentation.

// Concise per-locale landing copy. Keyed by the routed URL-path segment (the
// `[lang]` route param), which for code≠path locales differs from the BCP-47
// code (e.g. path `zh-cn` vs. code `zh-CN`). The short strings are
// locale-authored here, reusing the translated product description from each
// locale's `content/docs/<locale>/index.mdx`. Every routed non-default
// locale carries an entry; missing entries fall through to `notFound()`.
const LANDING_COPY: Record<
  string,
  {
    badge: string;
    tagline: string;
    lede: string;
    readDocs: string;
    quickStart: string;
  }
> = {
  es: {
    badge: 'Un perfil · veinte harnesses',
    tagline: 'Un perfil, todos los harnesses.',
    lede: 'Escribe un perfil compartido y Apothem lo lleva a la configuración nativa de veinte herramientas de programación con IA, entre ellas Claude Code, Grok Build, Gemini CLI, GitHub Copilot y Codex. Sirve para el trabajo en cualquier campo, desde el software hasta la investigación y la escritura.',
    readDocs: 'Leer la documentación',
    quickStart: 'Inicio rápido',
  },
  'zh-cn': {
    badge: '一个配置档案 · 二十个工具',
    tagline: '一个配置档案，适用于每个工具。',
    lede: '编写一个共享配置档案，Apothem 就会把它设置到二十个 AI 编程工具的原生配置中，其中包括 Claude Code、Grok Build、Gemini CLI、GitHub Copilot 和 Codex。它适用于任何领域的工作，从软件到研究和写作。',
    readDocs: '阅读文档',
    quickStart: '快速开始',
  },
  'pt-br': {
    badge: 'Um perfil · vinte harnesses',
    tagline: 'Um perfil, todos os harnesses.',
    lede: 'Escreva um único perfil compartilhado, e o Apothem o aplica na configuração nativa de vinte ferramentas de programação com IA, entre elas Claude Code, Grok Build, Gemini CLI, GitHub Copilot e Codex. Ele serve para trabalhos em qualquer área, do software à pesquisa e à escrita.',
    readDocs: 'Leia a documentação',
    quickStart: 'Início rápido',
  },
  fr: {
    badge: 'Un profil · vingt harnais',
    tagline: 'Un profil, tous les harnais.',
    lede: 'Écrivez un seul profil partagé, et Apothem le met en place dans la configuration native de vingt outils de codage par IA, dont Claude Code, Grok Build, Gemini CLI, GitHub Copilot et Codex. Il sert aux travaux de tous les domaines, du logiciel à la recherche et à la rédaction.',
    readDocs: 'Lire la documentation',
    quickStart: 'Démarrage rapide',
  },
  de: {
    badge: 'Ein Profil · zwanzig Harnesses',
    tagline: 'Ein Profil, jeder Harness.',
    lede: 'Schreiben Sie ein gemeinsames Profil, und Apothem richtet es in der nativen Konfiguration von zwanzig KI-Coding-Werkzeugen ein, darunter Claude Code, Grok Build, Gemini CLI, GitHub Copilot und Codex. Es dient der Arbeit in jedem Fachgebiet, von Software über Forschung bis zum Schreiben.',
    readDocs: 'Dokumentation lesen',
    quickStart: 'Schnellstart',
  },
  ja: {
    badge: '1 つのプロファイル · 20 のハーネス',
    tagline: '1 つのプロファイルを、すべてのハーネスに。',
    lede: '共有プロファイルを 1 つ書けば、Apothem が Claude Code、Grok Build、Gemini CLI、GitHub Copilot、Codex など、20 の AI コーディングツールのネイティブな設定に反映します。ソフトウェアから研究、執筆まで、あらゆる分野の作業に使えます。',
    readDocs: 'ドキュメントを読む',
    quickStart: 'クイックスタート',
  },
  ko: {
    badge: '프로필 하나 · 하니스 20개',
    tagline: '프로필 하나로 모든 하니스를.',
    lede: '공유 프로필 하나를 작성하면 Apothem이 Claude Code, Grok Build, Gemini CLI, GitHub Copilot, Codex를 포함한 AI 코딩 도구 20개의 네이티브 구성에 맞게 설정합니다. 소프트웨어부터 연구와 글쓰기까지 모든 분야의 작업에 쓸 수 있습니다.',
    readDocs: '문서 읽기',
    quickStart: '빠른 시작',
  },
  ru: {
    badge: 'Один профиль · двадцать харнессов',
    tagline: 'Один профиль для всех харнессов.',
    lede: 'Опишите один общий профиль, и Apothem перенесёт его в родную конфигурацию двадцати ИИ-инструментов для программирования, среди которых Claude Code, Grok Build, Gemini CLI, GitHub Copilot и Codex. Он подходит для работы в любой области: от программирования до исследований и написания текстов.',
    readDocs: 'Читать документацию',
    quickStart: 'Быстрый старт',
  },
  id: {
    badge: 'Satu profil · dua puluh harness',
    tagline: 'Satu profil, setiap harness.',
    lede: 'Tulis satu profil bersama, dan Apothem menyiapkannya dalam konfigurasi native dua puluh alat pengodean AI, di antaranya Claude Code, Grok Build, Gemini CLI, GitHub Copilot, dan Codex. Apothem melayani pekerjaan di bidang apa pun, dari perangkat lunak hingga riset dan penulisan.',
    readDocs: 'Baca dokumentasi',
    quickStart: 'Mulai cepat',
  },
  hi: {
    badge: 'एक प्रोफ़ाइल · बीस हार्नेस',
    tagline: 'एक प्रोफ़ाइल, हर हार्नेस के लिए।',
    lede: 'एक साझा प्रोफ़ाइल लिखें, और Apothem उसे बीस AI कोडिंग टूल के अपने कॉन्फ़िगरेशन में सेट अप कर देता है, जिनमें Claude Code, Grok Build, Gemini CLI, GitHub Copilot और Codex शामिल हैं। यह हर क्षेत्र के काम आता है, सॉफ़्टवेयर से लेकर शोध और लेखन तक।',
    readDocs: 'दस्तावेज़ पढ़ें',
    quickStart: 'झटपट शुरुआत',
  },
  ar: {
    badge: 'ملف تعريفي واحد · عشرون مساعدًا برمجيًا',
    tagline: 'ملف تعريفي واحد لكل مساعد برمجي.',
    lede: 'اكتب ملفًا تعريفيًا مشتركًا واحدًا، ويُعدّه Apothem في التهيئة الأصلية لعشرين أداة برمجة بالذكاء الاصطناعي، منها Claude Code وGrok Build وGemini CLI وGitHub Copilot وCodex. وهو يخدم العمل في أي مجال، من البرمجيات إلى البحث والكتابة.',
    readDocs: 'اقرأ التوثيق',
    quickStart: 'البدء السريع',
  },
};

export function generateStaticParams() {
  return ROUTED_NON_DEFAULT_LOCALES.map((lang) => ({ lang }));
}

export async function generateMetadata(props: {
  params: Promise<{ lang: string }>;
}): Promise<Metadata> {
  const { lang } = await props.params;
  const copy = LANDING_COPY[lang];
  if (!copy) notFound();
  return {
    title: 'Apothem',
    description: copy.tagline,
    alternates: buildAlternates(`/${lang}`),
  };
}

export default async function LocaleHome(props: {
  params: Promise<{ lang: string }>;
}) {
  const { lang } = await props.params;
  const copy = LANDING_COPY[lang];
  // `lang` is the routed URL-path segment (e.g. `zh-cn`, `pt-br`), which for
  // code≠path locales differs from the BCP-47 code (`zh-CN`, `pt-BR`); match on
  // `path`, not `code`, so those locales resolve instead of 404-ing.
  const locale = COHORT_LOCALES.find((l) => l.path === lang);
  if (!copy || !locale) notFound();

  return (
    <div className="flex min-h-screen flex-col">
      <LandingNav localePrefix={`/${lang}`} />
      <main
        id="main-content"
        dir={locale.dir}
        className="relative flex flex-1 items-center overflow-hidden"
      >
      <div
        aria-hidden
        className="apothem-grid pointer-events-none absolute inset-0"
      />
      <div className="relative mx-auto flex max-w-3xl flex-col items-center gap-8 px-4 py-24 text-center sm:px-6 sm:py-32">
        <div className="relative flex items-center justify-center">
          <div
            aria-hidden
            className="apothem-glow pointer-events-none absolute -inset-16 -z-10"
          />
          <AnimatedMark size={120} className="drop-shadow-sm" />
        </div>

        <div className="flex flex-col items-center gap-5">
          <Badge variant="accent" className="font-mono">
            {copy.badge}
          </Badge>
          <h1 className="text-balance text-5xl font-bold tracking-tight sm:text-6xl">
            Apothem
          </h1>
          <p className="max-w-2xl text-balance text-lg text-fd-muted-foreground sm:text-xl">
            {copy.tagline}
          </p>
          <p className="max-w-2xl text-balance text-base text-fd-muted-foreground">
            {copy.lede}
          </p>
        </div>

        <div className="flex flex-col items-center gap-3 sm:flex-row">
          <Button asChild size="lg">
            <Link href={`/${lang}/docs`}>
              <BookOpen className="size-4" />
              {copy.readDocs}
            </Link>
          </Button>
          <Button asChild size="lg" variant="outline">
            <Link href={`/${lang}/docs/install/quickstart`}>
              {copy.quickStart}
              <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>

        </div>
      </main>
      <LandingFooter version={pkg.version} localePrefix={`/${lang}`} />
    </div>
  );
}
