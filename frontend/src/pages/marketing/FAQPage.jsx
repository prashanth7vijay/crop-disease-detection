import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FiChevronDown } from "react-icons/fi";

const FAQS = [
  {
    question: "How accurate is the diagnosis?",
    answer:
      "Accuracy depends on image quality and how closely a photo resembles the training data (PlantVillage, captured under controlled conditions). Treat results as a strong first opinion, not a final diagnosis — always verify before taking significant action.",
  },
  {
    question: "What crops and diseases are supported?",
    answer:
      "The model currently covers a set of common crops (including tomato, potato, apple, corn, and grape) and their most frequent diseases, based on the PlantVillage dataset's class list.",
  },
  {
    question: "Is my data private?",
    answer:
      "Yes. Your uploaded images and prediction history are scoped to your account only, enforced by database and storage security rules — no other user can read or list your data.",
  },
  {
    question: "Do I need a data connection in the field?",
    answer:
      "Currently, yes — image upload and inference both require an internet connection. Offline, on-device prediction is on our future roadmap.",
  },
  {
    question: "Can I delete my prediction history?",
    answer:
      "Yes, any individual prediction can be deleted from your History page at any time, which also removes the associated image from storage.",
  },
  {
    question: "Is this a paid service?",
    answer:
      "CropCare AI is an academic project built for a final-year engineering portfolio, not a commercial product — it's free to use.",
  },
];

export default function FAQPage() {
  const [openIndex, setOpenIndex] = useState(0);

  return (
    <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="text-center">
        <h1 className="text-4xl font-extrabold text-slate-900 dark:text-white">
          Frequently Asked Questions
        </h1>
        <p className="mt-4 text-lg text-slate-500 dark:text-slate-400">
          Everything you need to know before your first diagnosis.
        </p>
      </div>

      <div className="mt-12 space-y-3">
        {FAQS.map((faq, index) => {
          const isOpen = openIndex === index;
          return (
            <div
              key={faq.question}
              className="rounded-2xl border border-slate-100 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden"
            >
              <button
                type="button"
                onClick={() => setOpenIndex(isOpen ? -1 : index)}
                aria-expanded={isOpen}
                className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left"
              >
                <span className="font-medium text-slate-900 dark:text-slate-100">
                  {faq.question}
                </span>
                <motion.span
                  animate={{ rotate: isOpen ? 180 : 0 }}
                  transition={{ duration: 0.2 }}
                  className="shrink-0 text-slate-400"
                >
                  <FiChevronDown size={18} />
                </motion.span>
              </button>
              <AnimatePresence initial={false}>
                {isOpen && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <p className="px-5 pb-4 text-sm leading-relaxed text-slate-500 dark:text-slate-400">
                      {faq.answer}
                    </p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}
      </div>
    </div>
  );
}