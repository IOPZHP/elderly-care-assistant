"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { api, Medication } from "@/lib/api";
import {
  ChatIcon,
  ClockIcon,
  HeartIcon,
  PillIcon,
  PlusIcon,
  SendIcon,
} from "@/components/icons";

const fallbackMedications: Medication[] = [
  { id: "morning", name: "Lisinopril", dosage: "10 mg", schedule: "8:00 AM" },
  { id: "evening", name: "Vitamin D", dosage: "1 tablet", schedule: "6:00 PM" },
];

const moods = [
  { name: "Great", face: "Joyful", color: "bg-sun/60" },
  { name: "Good", face: "Content", color: "bg-mint" },
  { name: "Okay", face: "Neutral", color: "bg-white" },
  { name: "Low", face: "Down", color: "bg-coral/20" },
];

type Message = { from: "assistant" | "user"; text: string };

export function CareDashboard() {
  const [medications, setMedications] = useState(fallbackMedications);
  const [medicationsOffline, setMedicationsOffline] = useState(false);
  const [selectedMood, setSelectedMood] = useState("");
  const [checkInNote, setCheckInNote] = useState("");
  const [checkInStatus, setCheckInStatus] = useState("");
  const [messages, setMessages] = useState<Message[]>([
    {
      from: "assistant",
      text: "Good morning. I am here if you need a reminder, a little company, or help planning your day.",
    },
  ]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [showMedicationForm, setShowMedicationForm] = useState(false);
  const [newMedication, setNewMedication] = useState({
    name: "",
    dosage: "",
    schedule: "",
  });
  const chatLogRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api
      .getMedications()
      .then((items) => {
        if (items.length) setMedications(items);
      })
      .catch(() => setMedicationsOffline(true));
  }, []);

  useEffect(() => {
    chatLogRef.current?.scrollTo({
      top: chatLogRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages]);

  function toggleMedication(id: Medication["id"]) {
    setMedications((current) =>
      current.map((medication) =>
        medication.id === id
          ? { ...medication, taken: !medication.taken }
          : medication,
      ),
    );
  }

  async function submitCheckIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedMood) {
      setCheckInStatus("Choose how you are feeling first.");
      return;
    }

    setCheckInStatus("Saving your check-in...");
    try {
      await api.createCheckIn({ mood: selectedMood, note: checkInNote });
      setCheckInStatus("Your check-in has been saved. Thank you.");
      setCheckInNote("");
    } catch {
      setCheckInStatus(
        "Your check-in is noted here. Connect the backend to save it for your care team.",
      );
    }
  }

  async function submitChat(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = chatInput.trim();
    if (!text || chatLoading) return;

    setChatInput("");
    setMessages((current) => [...current, { from: "user", text }]);
    setChatLoading(true);

    try {
      const result = await api.sendChat(text);
      const reply =
        result.reply ??
        result.response ??
        result.message ??
        "I received your message.";
      setMessages((current) => [...current, { from: "assistant", text: reply }]);
    } catch {
      setMessages((current) => [
        ...current,
        {
          from: "assistant",
          text: "I cannot reach the care service right now. If this is urgent, please contact your caregiver or emergency services.",
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  }

  async function submitMedication(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      const added = await api.addMedication(newMedication);
      setMedications((current) => [...current, added]);
    } catch {
      setMedications((current) => [
        ...current,
        { id: `local-${Date.now()}`, ...newMedication },
      ]);
      setMedicationsOffline(true);
    }
    setNewMedication({ name: "", dosage: "", schedule: "" });
    setShowMedicationForm(false);
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-ink/10 bg-cream/85 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-5 py-5 md:px-8">
          <a className="flex items-center gap-3" href="#main-content">
            <span className="grid h-11 w-11 place-items-center rounded-full bg-leaf text-white shadow-card">
              <HeartIcon className="h-5 w-5" />
            </span>
            <span>
              <span className="block font-serif text-2xl font-semibold leading-none">
                Kindred
              </span>
              <span className="text-xs font-bold uppercase tracking-[0.22em] text-leaf">
                Daily care
              </span>
            </span>
          </a>
          <div className="flex items-center gap-3">
            <span className="hidden text-sm font-semibold text-ink/65 sm:block">
              Wednesday, June 10
            </span>
            <button
              className="rounded-full border border-ink/15 bg-white px-4 py-2 text-sm font-bold shadow-sm transition hover:border-leaf hover:bg-mint"
              type="button"
            >
              Call caregiver
            </button>
          </div>
        </div>
      </header>

      <main
        className="paper-grid mx-auto max-w-7xl px-5 py-10 md:px-8 md:py-14"
        id="main-content"
      >
        <section className="rise mb-10 grid gap-6 lg:grid-cols-[1.5fr_0.7fr]">
          <div>
            <p className="mb-3 text-sm font-bold uppercase tracking-[0.2em] text-leaf">
              Your day at a glance
            </p>
            <h1 className="max-w-2xl font-serif text-5xl font-semibold leading-[0.98] tracking-tight md:text-7xl">
              Good morning,
              <span className="text-leaf"> Margaret.</span>
            </h1>
            <p className="mt-5 max-w-xl text-lg leading-8 text-ink/70">
              A gentle place for today&apos;s medicine, your daily check-in, and
              anything you would like to talk through.
            </p>
          </div>
          <aside className="rounded-[2rem] bg-ink p-6 text-white shadow-card">
            <div className="mb-7 flex items-center justify-between">
              <span className="text-sm font-bold uppercase tracking-[0.18em] text-white/60">
                Next up
              </span>
              <ClockIcon className="h-6 w-6 text-sun" />
            </div>
            <p className="font-serif text-3xl">Morning walk</p>
            <p className="mt-2 text-white/65">10:30 AM with Elena</p>
            <div className="mt-8 h-1.5 overflow-hidden rounded-full bg-white/15">
              <div className="h-full w-2/3 rounded-full bg-sun" />
            </div>
            <p className="mt-3 text-sm text-white/65">A calm start to the day</p>
          </aside>
        </section>

        <div className="grid gap-7 xl:grid-cols-[1fr_1fr]">
          <section
            aria-labelledby="medications-title"
            className="rise rounded-[2rem] border border-ink/10 bg-white/85 p-6 shadow-card md:p-8"
          >
            <div className="mb-6 flex items-start justify-between gap-4">
              <div className="flex gap-4">
                <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-coral/15 text-coral">
                  <PillIcon className="h-6 w-6" />
                </span>
                <div>
                  <p className="text-sm font-bold uppercase tracking-[0.18em] text-coral">
                    Today
                  </p>
                  <h2 className="font-serif text-3xl font-semibold" id="medications-title">
                    Medications
                  </h2>
                </div>
              </div>
              <button
                aria-expanded={showMedicationForm}
                className="grid h-11 w-11 shrink-0 place-items-center rounded-full border border-ink/15 transition hover:bg-mint"
                onClick={() => setShowMedicationForm((visible) => !visible)}
                title="Add medication"
                type="button"
              >
                <PlusIcon className="h-5 w-5" />
              </button>
            </div>

            {medicationsOffline && (
              <p className="mb-4 rounded-xl bg-sun/25 px-4 py-3 text-sm font-semibold" role="status">
                Showing local medication details while the care service is offline.
              </p>
            )}

            {showMedicationForm && (
              <form
                className="mb-5 grid gap-3 rounded-2xl bg-cream p-4"
                onSubmit={submitMedication}
              >
                <label className="text-sm font-bold">
                  Medication name
                  <input
                    className="mt-1 w-full rounded-xl border border-ink/15 bg-white px-4 py-3 font-normal"
                    onChange={(event) =>
                      setNewMedication({ ...newMedication, name: event.target.value })
                    }
                    required
                    value={newMedication.name}
                  />
                </label>
                <div className="grid gap-3 sm:grid-cols-2">
                  <label className="text-sm font-bold">
                    Dosage
                    <input
                      className="mt-1 w-full rounded-xl border border-ink/15 bg-white px-4 py-3 font-normal"
                      onChange={(event) =>
                        setNewMedication({
                          ...newMedication,
                          dosage: event.target.value,
                        })
                      }
                      required
                      value={newMedication.dosage}
                    />
                  </label>
                  <label className="text-sm font-bold">
                    Time
                    <input
                      className="mt-1 w-full rounded-xl border border-ink/15 bg-white px-4 py-3 font-normal"
                      onChange={(event) =>
                        setNewMedication({
                          ...newMedication,
                          schedule: event.target.value,
                        })
                      }
                      required
                      type="time"
                      value={newMedication.schedule}
                    />
                  </label>
                </div>
                <button className="rounded-xl bg-ink px-4 py-3 font-bold text-white" type="submit">
                  Add to schedule
                </button>
              </form>
            )}

            <ul className="space-y-3">
              {medications.map((medication) => (
                <li
                  className={`flex items-center gap-4 rounded-2xl border p-4 transition ${
                    medication.taken
                      ? "border-leaf/20 bg-mint/60"
                      : "border-ink/10 bg-white"
                  }`}
                  key={medication.id}
                >
                  <button
                    aria-label={`Mark ${medication.name} as ${
                      medication.taken ? "not taken" : "taken"
                    }`}
                    aria-pressed={medication.taken}
                    className={`grid h-11 w-11 shrink-0 place-items-center rounded-full border-2 text-lg font-bold ${
                      medication.taken
                        ? "border-leaf bg-leaf text-white"
                        : "border-ink/20 bg-white"
                    }`}
                    onClick={() => toggleMedication(medication.id)}
                    type="button"
                  >
                    {medication.taken ? "✓" : ""}
                  </button>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-lg font-bold">{medication.name}</p>
                    <p className="text-sm text-ink/60">{medication.dosage}</p>
                  </div>
                  <time className="rounded-full bg-cream px-3 py-2 text-sm font-bold">
                    {medication.schedule}
                  </time>
                </li>
              ))}
            </ul>
          </section>

          <section
            aria-labelledby="check-in-title"
            className="rise rounded-[2rem] bg-leaf p-6 text-white shadow-card md:p-8"
          >
            <p className="text-sm font-bold uppercase tracking-[0.18em] text-mint/75">
              Daily check-in
            </p>
            <h2 className="mt-1 font-serif text-4xl font-semibold" id="check-in-title">
              How are you feeling?
            </h2>
            <p className="mt-3 max-w-md leading-7 text-white/70">
              There is no wrong answer. A quick check-in helps your care team know how
              your day is going.
            </p>
            <form className="mt-7" onSubmit={submitCheckIn}>
              <fieldset>
                <legend className="sr-only">Choose your mood</legend>
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  {moods.map((mood) => (
                    <label
                      className={`cursor-pointer rounded-2xl border p-3 text-center transition ${
                        selectedMood === mood.name
                          ? "border-sun bg-white text-ink"
                          : "border-white/20 bg-white/10 hover:bg-white/20"
                      }`}
                      key={mood.name}
                    >
                      <input
                        checked={selectedMood === mood.name}
                        className="sr-only"
                        name="mood"
                        onChange={() => setSelectedMood(mood.name)}
                        type="radio"
                        value={mood.name}
                      />
                      <span
                        aria-hidden="true"
                        className={`mx-auto mb-2 block h-8 w-8 rounded-full border-2 border-current ${mood.color}`}
                      />
                      <span className="text-sm font-bold">{mood.name}</span>
                      <span className="sr-only">, {mood.face}</span>
                    </label>
                  ))}
                </div>
              </fieldset>
              <label className="mt-5 block text-sm font-bold text-white/85">
                Anything you would like to share? <span className="font-normal">(optional)</span>
                <textarea
                  className="mt-2 min-h-24 w-full resize-y rounded-2xl border border-white/20 bg-white px-4 py-3 text-ink placeholder:text-ink/45"
                  onChange={(event) => setCheckInNote(event.target.value)}
                  placeholder="I slept well and feel ready for the day..."
                  value={checkInNote}
                />
              </label>
              <button className="mt-4 w-full rounded-2xl bg-sun px-5 py-3.5 font-bold text-ink transition hover:bg-white" type="submit">
                Save my check-in
              </button>
              <p aria-live="polite" className="mt-3 min-h-6 text-sm text-white/75">
                {checkInStatus}
              </p>
            </form>
          </section>
        </div>

        <section
          aria-labelledby="chat-title"
          className="rise mt-7 overflow-hidden rounded-[2rem] border border-ink/10 bg-white shadow-card"
        >
          <div className="flex items-center gap-4 border-b border-ink/10 bg-mint/55 px-6 py-5 md:px-8">
            <span className="grid h-12 w-12 place-items-center rounded-2xl bg-leaf text-white">
              <ChatIcon className="h-6 w-6" />
            </span>
            <div>
              <p className="text-sm font-bold uppercase tracking-[0.18em] text-leaf">
                Care companion
              </p>
              <h2 className="font-serif text-3xl font-semibold" id="chat-title">
                Talk with Kindred
              </h2>
            </div>
          </div>
          <div
            aria-live="polite"
            className="max-h-96 min-h-56 space-y-4 overflow-y-auto p-6 md:p-8"
            ref={chatLogRef}
            role="log"
          >
            {messages.map((message, index) => (
              <div
                className={`flex ${message.from === "user" ? "justify-end" : "justify-start"}`}
                key={`${message.from}-${index}`}
              >
                <p
                  className={`max-w-2xl rounded-2xl px-5 py-4 leading-7 ${
                    message.from === "user"
                      ? "rounded-br-sm bg-ink text-white"
                      : "rounded-bl-sm bg-cream text-ink"
                  }`}
                >
                  {message.text}
                </p>
              </div>
            ))}
            {chatLoading && <p className="text-sm font-semibold text-ink/55">Kindred is responding...</p>}
          </div>
          <form
            className="flex gap-3 border-t border-ink/10 bg-cream/65 p-4 md:p-6"
            onSubmit={submitChat}
          >
            <label className="sr-only" htmlFor="chat-message">
              Message Kindred
            </label>
            <input
              className="min-w-0 flex-1 rounded-2xl border border-ink/15 bg-white px-5 py-3.5"
              id="chat-message"
              onChange={(event) => setChatInput(event.target.value)}
              placeholder="Ask a question or share what is on your mind..."
              value={chatInput}
            />
            <button
              aria-label="Send message"
              className="grid h-13 w-14 shrink-0 place-items-center rounded-2xl bg-coral text-white transition hover:bg-ink disabled:cursor-not-allowed disabled:opacity-50"
              disabled={chatLoading || !chatInput.trim()}
              type="submit"
            >
              <SendIcon className="h-5 w-5" />
            </button>
          </form>
        </section>
      </main>

      <footer className="border-t border-ink/10 px-5 py-8 text-center text-sm text-ink/55">
        Kindred supports daily care and does not replace medical advice. For an
        emergency, contact local emergency services.
      </footer>
    </div>
  );
}
