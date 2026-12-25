// The feature cards of the landing page.

import {
  Boxes,
  ScrollText,
  Workflow,
  RotateCcw,
  ShieldCheck,
  BrainCircuit,
  Fingerprint,
  Layers,
  Eye,
} from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';

/**
 * Landing feature section. Each card states one concrete capability backed by
 * a named command or surface — no claim without adjacent evidence.
 */

type Feature = {
  icon: LucideIcon;
  title: string;
  body: string;
};

const features: Feature[] = [
  {
    icon: Layers,
    title: 'One profile, twenty harnesses',
    body: 'You keep one profile at ~/.config/apothem/profile.yaml. Apothem turns it into the configuration of twenty tools, each in the format that tool reads.',
  },
  {
    icon: Boxes,
    title: 'More than rules',
    body: 'Rules, skills, subagents, commands, hooks, output styles and status lines come from one source, for every tool that can use them.',
  },
  {
    icon: ScrollText,
    title: 'Checks included',
    body: 'A set of checks for your rules, skills and docs ships with Apothem. Run python -m apothem.conformity.gate to list what to fix; it blocks nothing unless you ask it to.',
  },
  {
    icon: Workflow,
    title: 'Planning and research commands',
    body: '/plan takes a request from specification to finished phases. /research takes a question through thirteen stages to a reviewed paper. When either asks you to choose, it recommends an option.',
  },
  {
    icon: ShieldCheck,
    title: 'Nine reviews in one run',
    body: '/audit checks code, security, architecture, user experience, accessibility, docs, dependencies, supply chain and threats, then gives you one report. /elevate fixes what it finds.',
  },
  {
    icon: BrainCircuit,
    title: 'Memory across sessions',
    body: 'Memory files carry your conventions from one session to the next. Learning from past sessions is off until you turn it on.',
  },
  {
    icon: Fingerprint,
    title: 'Signed releases',
    body: 'Every release comes with a signature, a list of its components (SBOM) and proof of where it was built (SLSA), so you can check what you install.',
  },
  {
    icon: Eye,
    title: 'Preview before any write',
    body: "apothem diff --harness <name> shows every change to a tool's configuration before you install it.",
  },
  {
    icon: RotateCcw,
    title: 'Easy to undo',
    body: 'Every install backs up what it replaces, and apothem rollback restores it. apothem verify finds files that changed. Uninstall removes only the files Apothem wrote and lists any it kept.',
  },
];

/** The landing page's grid of feature cards. */
export function FeatureGrid() {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {features.map((f) => {
        const Icon = f.icon;
        return (
          <Card key={f.title} className="gap-3">
            <CardHeader className="gap-3">
              <span className="inline-flex size-10 items-center justify-center rounded-lg border border-[color-mix(in_oklch,var(--primary)_30%,transparent)] bg-[color-mix(in_oklch,var(--primary)_12%,transparent)] text-[var(--primary)]">
                <Icon className="size-5" />
              </span>
              <CardTitle className="text-base">{f.title}</CardTitle>
            </CardHeader>
            <CardDescription className="leading-relaxed">
              {f.body}
            </CardDescription>
          </Card>
        );
      })}
    </div>
  );
}
