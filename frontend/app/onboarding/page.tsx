"use client";

import { AliceExperience } from "./components/AliceExperience";
import { Waitlist } from "../liste-attente/Waitlist";
import { WAITLIST_MODE } from "@/lib/waitlist";

export default function OnboardingPage() {
  return WAITLIST_MODE ? <Waitlist /> : <AliceExperience />;
}
