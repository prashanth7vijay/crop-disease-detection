import { createContext, useCallback, useEffect, useMemo, useState } from "react";
import PropTypes from "prop-types";
import toast from "react-hot-toast";

import {
  changeUserPassword,
  loginWithEmail,
  logout as firebaseLogout,
  registerWithEmail,
  sendPasswordReset,
  subscribeToAuthChanges,
  updateUserDisplayName,
} from "../firebase/authService";
import { getBackendProfile } from "../services/authApiService";
import { getFriendlyAuthErrorMessage } from "../utils/errorMessages";

export const AuthContext = createContext(undefined);

export function AuthProvider({ children }) {
  const [currentUser, setCurrentUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);

  const refreshProfile = useCallback(async () => {
    try {
      const backendProfile = await getBackendProfile();
      setProfile(backendProfile);
    } catch {
    }
  }, []);

  useEffect(() => {
    const unsubscribe = subscribeToAuthChanges(async (user) => {
      setCurrentUser(user);
      if (user) {
        await refreshProfile();
      } else {
        setProfile(null);
      }
      setAuthLoading(false);
    });
    return unsubscribe;
  }, [refreshProfile]);

  const login = useCallback(async (email, password, rememberMe) => {
    try {
      await loginWithEmail(email, password, rememberMe);
    } catch (error) {
      throw new Error(getFriendlyAuthErrorMessage(error));
    }
  }, []);

  const register = useCallback(async (email, password, displayName) => {
    try {
      await registerWithEmail(email, password, displayName);
    } catch (error) {
      throw new Error(getFriendlyAuthErrorMessage(error));
    }
  }, []);

  const logout = useCallback(async () => {
    await firebaseLogout();
    toast.success("You've been logged out.");
  }, []);

  const resetPassword = useCallback(async (email) => {
    try {
      await sendPasswordReset(email);
    } catch (error) {
      throw new Error(getFriendlyAuthErrorMessage(error));
    }
  }, []);

  const updateDisplayName = useCallback(async (displayName) => {
    try {
      await updateUserDisplayName(displayName);
      setCurrentUser((prev) => (prev ? { ...prev, displayName } : prev));
      toast.success("Display name updated.");
    } catch (error) {
      throw new Error(getFriendlyAuthErrorMessage(error));
    }
  }, []);

  const changePassword = useCallback(async (currentPassword, newPassword) => {
    try {
      await changeUserPassword(currentPassword, newPassword);
      toast.success("Password changed successfully.");
    } catch (error) {
      throw new Error(getFriendlyAuthErrorMessage(error));
    }
  }, []);

  const value = useMemo(
    () => ({
      currentUser,
      profile,
      authLoading,
      isAuthenticated: Boolean(currentUser),
      login,
      register,
      logout,
      resetPassword,
      updateDisplayName,
      changePassword,
      refreshProfile,
    }),
    [
      currentUser,
      profile,
      authLoading,
      login,
      register,
      logout,
      resetPassword,
      updateDisplayName,
      changePassword,
      refreshProfile,
    ]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

AuthProvider.propTypes = {
  children: PropTypes.node.isRequired,
};