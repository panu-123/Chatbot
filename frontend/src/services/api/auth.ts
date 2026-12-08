import { apiRequest, resetCsrfToken } from "./client";

// Mirrors apps.authentication.serializers.UserSerializer
export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  account_type: "teacher" | "student" | "employee";
  is_active: boolean;
  date_joined: string;
}

export interface RegistrationData {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  account_type: "teacher" | "student" | "employee";
}

export function getCurrentUser() {
  return apiRequest<User>("/auth/me/");
}

export function register(data: RegistrationData) {
  return apiRequest<{ detail: string; user: User }>("/auth/register/", {
    method: "POST",
    body: data,
  });
}

export async function login(email: string, password: string) {
  const data = await apiRequest<{ detail: string; user: User }>("/auth/login/", {
    method: "POST",
    body: { email, password },
  });
  // Django rotates the CSRF token on login, so fetch a fresh one next time.
  resetCsrfToken();
  return data.user;
}

export async function logout() {
  await apiRequest("/auth/logout/", { method: "POST", body: {} });
  resetCsrfToken();
}
