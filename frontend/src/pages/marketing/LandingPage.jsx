import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  FiActivity,
  FiArrowRight,
  FiCamera,
  FiClock,
  FiShield,
  FiUploadCloud,
} from "react-icons/fi";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";
import { Button } from "../../components/common/Button";
import { Card } from "../../components/common/Card";

const FEATURES = [
  {
    icon: FiUploadCloud,
    title: "Instant Upload",
    description: "Drag, drop, or snap a photo of any crop leaf — no special equipment needed.",
  },
  {
    icon: FiActivity,
    title: "AI-Powered Diagnosis",
    description: "A trained deep learning model identifies the disease with a confidence score.",
  },
  {
    icon: FiClock,
    title: "Results in Seconds",
    description: "No waiting for a lab or an agronomist visit — get an answer right away.",
  },
  {
    icon: FiShield,
    title: "Private by Design",
    description: "Your uploads and history are yours alone, protected by per-account access rules.",
  },
];

const STEPS = [
  { number: "01", title: "Upload a photo", description: "Take a clear photo of the affected leaf, or upload an existing one." },
  { number: "02", title: "AI analyzes it", description: "Our EfficientNet-based model scans the image for disease patterns." },
  { number: "03", title: "Get your diagnosis", description: "See the disease name, confidence score, and next steps in seconds." },
];

const containerVariants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.1 } },
};

const itemVariants = {
  hidden: { opacity: 0, y: 16 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: "easeOut" } },
};

export default function LandingPage() {
  const { isAuthenticated } = useAuth();

  return (
    <div>
      {/* Hero */}
      <section className="relative overflow-hidden px-4 pt-16 pb-20 sm:px-6 lg:px-8 lg:pt-24 lg:pb-28">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -top-32 left-1/2 h-96 w-[40rem] -translate-x-1/2 rounded-full bg-brand-300/30 dark:bg-brand-700/20 blur-3xl"
        />
        <div className="relative mx-auto max-w-3xl text-center">
          <motion.span
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="inline-flex items-center gap-1.5 rounded-full bg-brand-50 dark:bg-brand-900/30 px-3.5 py-1.5 text-xs font-medium text-brand-700 dark:text-brand-300"
          >
            🌱 Built on EfficientNetB0 + PlantVillage
          </motion.span>

          <motion.h1
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.05 }}
            className="mt-5 text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white sm:text-5xl lg:text-6xl"
          >
            Know what&apos;s wrong with your crop{" "}
            <span className="bg-brand-gradient bg-clip-text text-transparent">in seconds</span>
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="mx-auto mt-5 max-w-xl text-lg text-slate-500 dark:text-slate-400"
          >
            Upload a photo of any affected leaf and get an instant, AI-powered
            disease diagnosis with a confidence score — so you can act before
            it spreads.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.15 }}
            className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row"
          >
            <Link to={isAuthenticated ? ROUTES.UPLOAD : ROUTES.REGISTER}>
              <Button variant="primary" size="lg" rightIcon={<FiArrowRight size={18} />}>
                {isAuthenticated ? "Analyze a Crop" : "Get Started Free"}
              </Button>
            </Link>
            <Link to={ROUTES.ABOUT}>
              <Button variant="outline" size="lg">Learn More</Button>
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Features */}
      <section className="px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-6xl">
          <div className="mx-auto max-w-xl text-center">
            <h2 className="text-3xl font-bold text-slate-900 dark:text-white">
              Everything you need to protect your yield
            </h2>
            <p className="mt-3 text-slate-500 dark:text-slate-400">
              A focused toolset built specifically for fast, reliable crop diagnosis.
            </p>
          </div>

          <motion.div
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true, amount: 0.2 }}
            className="mt-12 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4"
          >
            {FEATURES.map(({ icon: Icon, title, description }) => (
              <motion.div key={title} variants={itemVariants}>
                <Card hoverable className="h-full">
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-brand-50 dark:bg-brand-900/30 text-brand-600 dark:text-brand-400">
                    <Icon size={20} />
                  </div>
                  <h3 className="mt-4 font-semibold text-slate-900 dark:text-white">{title}</h3>
                  <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">{description}</p>
                </Card>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* How it works */}
      <section className="bg-slate-50 dark:bg-slate-900/40 px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-5xl">
          <div className="mx-auto max-w-xl text-center">
            <h2 className="text-3xl font-bold text-slate-900 dark:text-white">How it works</h2>
            <p className="mt-3 text-slate-500 dark:text-slate-400">
              Three simple steps between a worried glance at your field and a clear answer.
            </p>
          </div>

          <div className="mt-12 grid grid-cols-1 gap-8 sm:grid-cols-3">
            {STEPS.map((step, index) => (
              <motion.div
                key={step.number}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: index * 0.1 }}
                className="text-center"
              >
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-brand-gradient text-lg font-bold text-white">
                  {step.number}
                </div>
                <h3 className="mt-4 font-semibold text-slate-900 dark:text-white">{step.title}</h3>
                <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">{step.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="px-4 py-20 sm:px-6 lg:px-8">
        <motion.div
          initial={{ opacity: 0, scale: 0.97 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.4 }}
          className="mx-auto max-w-4xl rounded-3xl bg-brand-gradient px-8 py-14 text-center shadow-lg"
        >
          <FiCamera className="mx-auto mb-4 text-white/90" size={32} />
          <h2 className="text-3xl font-bold text-white">Ready to check your crop?</h2>
          <p className="mx-auto mt-3 max-w-md text-brand-100">
            Create a free account and get your first diagnosis in under a minute.
          </p>
          <Link to={isAuthenticated ? ROUTES.UPLOAD : ROUTES.REGISTER} className="mt-6 inline-block">
            <Button
              variant="secondary"
              size="lg"
              className="bg-white text-brand-700 hover:bg-brand-50"
            >
              {isAuthenticated ? "Go to Upload" : "Get Started Free"}
            </Button>
          </Link>
        </motion.div>
      </section>
    </div>
  );
}