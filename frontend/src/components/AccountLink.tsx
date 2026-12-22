"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";

type User = {
  roles?: string[];
  must_change_password?: boolean;
};

function getWorkspace(roles: string[] = []) {
  if (roles.includes("Director")) return "/director";
  if (roles.includes("Content Admin")) return "/admin";
  if (roles.includes("HR Manager")) return "/hr";
  return "/dashboard";
}

export default function AccountLink() {
  const router = useRouter();
  const [checking, setChecking] = useState(false);

  async function openAccount() {
    if (checking) return;
    setChecking(true);

    try {
      const user = await api<User>("/api/v1/auth/profile/");
      if (user.must_change_password) {
        router.push("/account/security?required=1");
        return;
      }
      router.push(getWorkspace(user.roles));
    } catch {
      router.push("/login");
    } finally {
      setChecking(false);
    }
  }

  return (
    <button
      type="button"
      className="button button-primary button-small"
      onClick={openAccount}
      disabled={checking}
    >
      {checking ? "در حال بررسی..." : "حساب کاربری"}
    </button>
  );
}
