import { useState } from "react";
import { Link } from "react-router-dom";
import { FiArrowLeft, FiMail } from "react-icons/fi";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";
import { validateEmail } from "../../utils/validators";
import { Input } from "../../components/common/Input";
import { Button } from "../../components/common/Button";

export default function ForgotPasswordPage() {
  const { resetPassword } = useAuth();

  const [email, setEmail] = useState("");
  const [emailError, setEmailError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isSubmitted, setIsSubmitted] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const error = validateEmail(email);
    setEmailError(error || "");
    if (error) return;

    setIsSubmitting(true);
    try {
      await resetPassword(email.trim());
    } catch {
    } finally {
      setIsSubmitting(false);
      setIsSubmitted(true);
    }
  }

  if (isSubmitted) {
    return (
      <div className="text-center">
        <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-brand-50 dark:bg-brand-900/30 text-brand-600">
          <FiMail size={22} />
        </div>
        <h1 className="text-xl font-bold text-slate-900 dark:text-white">Check your inbox</h1>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          If an account exists for <strong>{email}</strong>, we&apos;ve sent a link to
          reset your password.
        </p>
        <Link to={ROUTES.LOGIN} className="mt-6 inline-flex items-center gap-1.5 text-sm font-medium text-brand-600 dark:text-brand-400 hover:underline">
          <FiArrowLeft size={14} /> Back to login
        </Link>
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Reset your password</h1>
      <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">
        Enter your email and we&apos;ll send you a link to reset your password.
      </p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4" noValidate>
        <Input
          label="Email"
          type="email"
          name="email"
          autoComplete="email"
          placeholder="you@example.com"
          value={email}
          onChange={(event) => {
            setEmail(event.target.value);
            setEmailError("");
          }}
          error={emailError}
          leftIcon={<FiMail size={16} />}
        />

        <Button type="submit" variant="primary" fullWidth isLoading={isSubmitting}>
          Send Reset Link
        </Button>
      </form>

      <Link
        to={ROUTES.LOGIN}
        className="mt-6 flex items-center justify-center gap-1.5 text-sm font-medium text-slate-500 dark:text-slate-400 hover:text-brand-600 dark:hover:text-brand-400"
      >
        <FiArrowLeft size={14} /> Back to login
      </Link>
    </div>
  );
}