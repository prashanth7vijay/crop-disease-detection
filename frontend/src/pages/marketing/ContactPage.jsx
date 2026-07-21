import { useState } from "react";
import { motion } from "framer-motion";
import { FiMail, FiMapPin, FiSend } from "react-icons/fi";
import toast from "react-hot-toast";

import { validateEmail } from "../../utils/validators";
import { Input } from "../../components/common/Input";
import { Button } from "../../components/common/Button";
import { Card } from "../../components/common/Card";

export default function ContactPage() {
  const [formValues, setFormValues] = useState({ name: "", email: "", message: "" });
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setFormValues((prev) => ({ ...prev, [name]: value }));
    setErrors((prev) => ({ ...prev, [name]: undefined }));
  }

  function validate() {
    const nextErrors = {
      name: formValues.name.trim() ? null : "Please enter your name.",
      email: validateEmail(formValues.email),
      message: formValues.message.trim().length >= 10 ? null : "Message must be at least 10 characters.",
    };
    setErrors(nextErrors);
    return Object.values(nextErrors).every((error) => !error);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (!validate()) return;

    setIsSubmitting(true);
    await new Promise((resolve) => setTimeout(resolve, 600));
    setIsSubmitting(false);
    toast.success("Message sent! We'll get back to you soon.");
    setFormValues({ name: "", email: "", message: "" });
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-16 sm:px-6 lg:px-8">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="text-center"
      >
        <h1 className="text-4xl font-extrabold text-slate-900 dark:text-white">Get in Touch</h1>
        <p className="mx-auto mt-4 max-w-xl text-lg text-slate-500 dark:text-slate-400">
          Questions, feedback, or a bug report? We&apos;d love to hear from you.
        </p>
      </motion.div>

      <div className="mt-12 grid grid-cols-1 gap-8 lg:grid-cols-5">
        <Card className="lg:col-span-3">
          <form onSubmit={handleSubmit} className="space-y-4" noValidate>
            <Input
              label="Your Name"
              name="name"
              value={formValues.name}
              onChange={handleChange}
              error={errors.name}
              placeholder="Jane Farmer"
            />
            <Input
              label="Email"
              type="email"
              name="email"
              value={formValues.email}
              onChange={handleChange}
              error={errors.email}
              placeholder="you@example.com"
            />
            <div className="w-full">
              <label htmlFor="message" className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">
                Message
              </label>
              <textarea
                id="message"
                name="message"
                rows={5}
                value={formValues.message}
                onChange={handleChange}
                aria-invalid={Boolean(errors.message)}
                placeholder="How can we help?"
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-4 py-2.5 text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:border-brand-500"
              />
              {errors.message && (
                <p role="alert" className="mt-1.5 text-sm text-red-500">{errors.message}</p>
              )}
            </div>
            <Button type="submit" variant="primary" isLoading={isSubmitting} rightIcon={<FiSend size={16} />}>
              Send Message
            </Button>
          </form>
        </Card>

        <div className="space-y-4 lg:col-span-2">
          <Card>
            <div className="flex items-start gap-3">
              <FiMail className="mt-0.5 text-brand-600 dark:text-brand-400" size={18} />
              <div>
                <h3 className="font-semibold text-slate-900 dark:text-white">Email</h3>
                <p className="text-sm text-slate-500 dark:text-slate-400">support@cropcare.ai</p>
              </div>
            </div>
          </Card>
          <Card>
            <div className="flex items-start gap-3">
              <FiMapPin className="mt-0.5 text-brand-600 dark:text-brand-400" size={18} />
              <div>
                <h3 className="font-semibold text-slate-900 dark:text-white">Project</h3>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                  A final-year academic engineering project, not a commercial service.
                </p>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}