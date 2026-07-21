import { useState } from "react";
import { format } from "date-fns";
import { FiActivity, FiCalendar, FiLock, FiLogOut, FiMail, FiUser } from "react-icons/fi";

import { useAuth } from "../../hooks/useAuth";
import {
  validateConfirmPassword,
  validateDisplayName,
  validatePassword,
} from "../../utils/validators";
import { Card } from "../../components/common/Card";
import { Input } from "../../components/common/Input";
import { Button } from "../../components/common/Button";

function DisplayNameForm() {
  const { currentUser, updateDisplayName } = useAuth();
  const [displayName, setDisplayName] = useState(currentUser?.displayName || "");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const validationError = validateDisplayName(displayName);
    setError(validationError || "");
    if (validationError) return;

    setIsSubmitting(true);
    try {
      await updateDisplayName(displayName.trim());
    } catch (err) {
      setError(err.message);
    } finally {
      setIsSubmitting(false);
    }
  }

  const isUnchanged = displayName.trim() === (currentUser?.displayName || "").trim();

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="Display Name"
        value={displayName}
        onChange={(event) => {
          setDisplayName(event.target.value);
          setError("");
        }}
        error={error}
        leftIcon={<FiUser size={16} />}
      />
      <Button type="submit" variant="primary" isLoading={isSubmitting} disabled={isUnchanged}>
        Save Changes
      </Button>
    </form>
  );
}

function ChangePasswordForm() {
  const { changePassword } = useAuth();
  const [values, setValues] = useState({ currentPassword: "", newPassword: "", confirmPassword: "" });
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setValues((prev) => ({ ...prev, [name]: value }));
    setErrors((prev) => ({ ...prev, [name]: undefined }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const nextErrors = {
      currentPassword: values.currentPassword ? null : "Please enter your current password.",
      newPassword: validatePassword(values.newPassword),
      confirmPassword: validateConfirmPassword(values.newPassword, values.confirmPassword),
    };
    setErrors(nextErrors);
    if (Object.values(nextErrors).some(Boolean)) return;

    setIsSubmitting(true);
    try {
      await changePassword(values.currentPassword, values.newPassword);
      setValues({ currentPassword: "", newPassword: "", confirmPassword: "" });
    } catch (err) {
      setErrors((prev) => ({ ...prev, currentPassword: err.message }));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="Current Password"
        type="password"
        name="currentPassword"
        autoComplete="current-password"
        value={values.currentPassword}
        onChange={handleChange}
        error={errors.currentPassword}
        leftIcon={<FiLock size={16} />}
      />
      <Input
        label="New Password"
        type="password"
        name="newPassword"
        autoComplete="new-password"
        value={values.newPassword}
        onChange={handleChange}
        error={errors.newPassword}
        leftIcon={<FiLock size={16} />}
      />
      <Input
        label="Confirm New Password"
        type="password"
        name="confirmPassword"
        autoComplete="new-password"
        value={values.confirmPassword}
        onChange={handleChange}
        error={errors.confirmPassword}
        leftIcon={<FiLock size={16} />}
      />
      <Button type="submit" variant="primary" isLoading={isSubmitting}>
        Update Password
      </Button>
    </form>
  );
}

export default function ProfilePage() {
  const { currentUser, profile, logout } = useAuth();

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Profile</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Manage your account information and security settings.
        </p>
      </div>

      <Card>
        <div className="flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-brand-gradient text-2xl font-semibold text-white">
            {(currentUser?.displayName || currentUser?.email || "?").charAt(0).toUpperCase()}
          </div>
          <div>
            <p className="text-lg font-semibold text-slate-900 dark:text-white">
              {currentUser?.displayName || "Unnamed User"}
            </p>
            <p className="flex items-center gap-1.5 text-sm text-slate-500 dark:text-slate-400">
              <FiMail size={14} /> {currentUser?.email}
            </p>
          </div>
        </div>

        <div className="mt-5 grid grid-cols-2 gap-4 border-t border-slate-100 dark:border-slate-800 pt-5">
          <div className="flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
            <FiActivity size={15} />
            {profile?.predictionCount ?? 0} predictions made
          </div>
          <div className="flex items-center gap-2 text-sm text-slate-500 dark:text-slate-400">
            <FiCalendar size={15} />
            Member since{" "}
            {profile?.createdAt ? format(new Date(profile.createdAt), "MMM yyyy") : "—"}
          </div>
        </div>
      </Card>

      <Card>
        <h2 className="mb-4 font-semibold text-slate-900 dark:text-white">Display Name</h2>
        <DisplayNameForm />
      </Card>

      <Card>
        <h2 className="mb-4 font-semibold text-slate-900 dark:text-white">Change Password</h2>
        <ChangePasswordForm />
      </Card>

      <Card>
        <h2 className="mb-1 font-semibold text-slate-900 dark:text-white">Log Out</h2>
        <p className="mb-4 text-sm text-slate-500 dark:text-slate-400">
          End your current session on this device.
        </p>
        <Button variant="danger" onClick={logout} leftIcon={<FiLogOut size={16} />}>
          Log Out
        </Button>
      </Card>
    </div>
  );
}