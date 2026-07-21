import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { FiEye, FiEyeOff, FiLock, FiMail, FiUser } from "react-icons/fi";
import toast from "react-hot-toast";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";
import {
  validateConfirmPassword,
  validateDisplayName,
  validateEmail,
  validatePassword,
} from "../../utils/validators";
import { Input } from "../../components/common/Input";
import { Button } from "../../components/common/Button";

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [formValues, setFormValues] = useState({
    displayName: "",
    email: "",
    password: "",
    confirmPassword: "",
  });
  const [showPassword, setShowPassword] = useState(false);
  const [fieldErrors, setFieldErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setFormValues((prev) => ({ ...prev, [name]: value }));
    setFieldErrors((prev) => ({ ...prev, [name]: undefined }));
  }

  function validate() {
    const errors = {
      displayName: validateDisplayName(formValues.displayName),
      email: validateEmail(formValues.email),
      password: validatePassword(formValues.password),
      confirmPassword: validateConfirmPassword(formValues.password, formValues.confirmPassword),
    };
    setFieldErrors(errors);
    return Object.values(errors).every((error) => !error);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError("");
    if (!validate()) return;

    setIsSubmitting(true);
    try {
      await register(formValues.email.trim(), formValues.password, formValues.displayName.trim());
      toast.success("Account created! Welcome to CropCare AI.");
      navigate(ROUTES.DASHBOARD, { replace: true });
    } catch (error) {
      setFormError(error.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Create your account</h1>
      <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">
        Start diagnosing crop diseases in seconds — free to get started.
      </p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4" noValidate>
        <Input
          label="Full Name"
          type="text"
          name="displayName"
          autoComplete="name"
          placeholder="Jane Farmer"
          value={formValues.displayName}
          onChange={handleChange}
          error={fieldErrors.displayName}
          leftIcon={<FiUser size={16} />}
        />

        <Input
          label="Email"
          type="email"
          name="email"
          autoComplete="email"
          placeholder="you@example.com"
          value={formValues.email}
          onChange={handleChange}
          error={fieldErrors.email}
          leftIcon={<FiMail size={16} />}
        />

        <Input
          label="Password"
          type={showPassword ? "text" : "password"}
          name="password"
          autoComplete="new-password"
          placeholder="At least 6 characters"
          value={formValues.password}
          onChange={handleChange}
          error={fieldErrors.password}
          leftIcon={<FiLock size={16} />}
          rightElement={
            <button
              type="button"
              onClick={() => setShowPassword((prev) => !prev)}
              aria-label={showPassword ? "Hide password" : "Show password"}
              className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
            >
              {showPassword ? <FiEyeOff size={16} /> : <FiEye size={16} />}
            </button>
          }
        />

        <Input
          label="Confirm Password"
          type={showPassword ? "text" : "password"}
          name="confirmPassword"
          autoComplete="new-password"
          placeholder="Re-enter your password"
          value={formValues.confirmPassword}
          onChange={handleChange}
          error={fieldErrors.confirmPassword}
          leftIcon={<FiLock size={16} />}
        />

        {formError && (
          <p role="alert" className="rounded-lg bg-red-50 dark:bg-red-900/20 px-3 py-2 text-sm text-red-600 dark:text-red-400">
            {formError}
          </p>
        )}

        <Button type="submit" variant="primary" fullWidth isLoading={isSubmitting}>
          Create Account
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">
        Already have an account?{" "}
        <Link to={ROUTES.LOGIN} className="font-medium text-brand-600 dark:text-brand-400 hover:underline">
          Log in
        </Link>
      </p>
    </div>
  );
}