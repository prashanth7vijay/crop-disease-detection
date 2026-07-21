import { motion } from "framer-motion";
import { FiCpu, FiDatabase, FiTarget } from "react-icons/fi";

import { Card } from "../../components/common/Card";

const PILLARS = [
  {
    icon: FiTarget,
    title: "Our Mission",
    description:
      "Crop disease often goes undiagnosed until it's already spread — by the time a farmer can reach an agronomist, the damage is done. CropCare AI puts a fast, first-pass diagnosis in every farmer's pocket.",
  },
  {
    icon: FiDatabase,
    title: "The Dataset",
    description:
      "Our model is trained on the PlantVillage dataset — tens of thousands of labeled leaf images spanning dozens of crop and disease combinations, captured under controlled conditions.",
  },
  {
    icon: FiCpu,
    title: "The Model",
    description:
      "We use transfer learning on EfficientNetB0, a convolutional architecture chosen specifically for its strong accuracy-per-compute tradeoff — fast enough to run without specialized hardware.",
  },
];

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-16 sm:px-6 lg:px-8">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="text-center"
      >
        <h1 className="text-4xl font-extrabold text-slate-900 dark:text-white">About CropCare AI</h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-slate-500 dark:text-slate-400">
          An academic final-year engineering project exploring how modern
          computer vision can put reliable, instant crop diagnostics
          directly into a farmer&apos;s hands.
        </p>
      </motion.div>

      <div className="mt-14 grid grid-cols-1 gap-6 sm:grid-cols-3">
        {PILLARS.map(({ icon: Icon, title, description }, index) => (
          <motion.div
            key={title}
            initial={{ opacity: 0, y: 16 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: index * 0.1 }}
          >
            <Card className="h-full">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-brand-50 dark:bg-brand-900/30 text-brand-600 dark:text-brand-400">
                <Icon size={20} />
              </div>
              <h2 className="mt-4 font-semibold text-slate-900 dark:text-white">{title}</h2>
              <p className="mt-2 text-sm leading-relaxed text-slate-500 dark:text-slate-400">
                {description}
              </p>
            </Card>
          </motion.div>
        ))}
      </div>

      <motion.div
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
        transition={{ duration: 0.4, delay: 0.2 }}
        className="mt-14 rounded-2xl border border-amber-200 dark:border-amber-900/40 bg-amber-50 dark:bg-amber-900/10 p-6 text-sm text-amber-800 dark:text-amber-300"
      >
        <strong className="font-semibold">A note on accuracy:</strong> CropCare AI is
        a decision-support tool, not a replacement for a licensed
        agronomist. Predictions are trained on a research dataset captured
        under controlled conditions, and results may vary on real-world
        field photos — always confirm a diagnosis before taking major
        action.
      </motion.div>
    </div>
  );
}