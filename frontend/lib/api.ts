export type Medication = {
  id: string | number;
  name: string;
  dosage: string;
  schedule: string;
  taken?: boolean;
};

export type CheckIn = {
  id: string | number;
  mood: string;
  note?: string;
  created_at?: string;
};

export type ChatReply = {
  reply?: string;
  message?: string;
  response?: string;
};

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ??
  "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });

  if (!response.ok) {
    throw new Error(`The care service returned ${response.status}.`);
  }

  return response.json() as Promise<T>;
}

export const api = {
  getMedications: () => request<Medication[]>("/medications"),
  addMedication: (medication: Omit<Medication, "id">) =>
    request<Medication>("/medications", {
      method: "POST",
      body: JSON.stringify(medication),
    }),
  createCheckIn: (checkIn: Omit<CheckIn, "id" | "created_at">) =>
    request<CheckIn>("/checkins", {
      method: "POST",
      body: JSON.stringify(checkIn),
    }),
  sendChat: (message: string) =>
    request<ChatReply>("/chat", {
      method: "POST",
      body: JSON.stringify({ message }),
    }),
};
