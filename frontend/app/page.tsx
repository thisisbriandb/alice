"use client";

import { AliceExperience } from "./onboarding/components/AliceExperience";
import { Waitlist } from "./liste-attente/Waitlist";
import { WAITLIST_MODE } from "@/lib/waitlist";

export default function Home() {
  return WAITLIST_MODE ? <Waitlist /> : <AliceExperience />;
}
