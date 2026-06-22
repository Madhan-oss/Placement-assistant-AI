import { useState } from "react";
import toast from "react-hot-toast";
import Layout from "../components/Layout";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Profile() {
  const { user, updateUser } = useAuth();
  const [form, setForm] = useState({
    name: user?.name || "",
    cgpa: user?.cgpa ?? "",
    department: user?.department || "",
    year: user?.year ?? "",
    telegram_chat_id: user?.telegram_chat_id || "",
  });
  const [saving, setSaving] = useState(false);

  const handleChange = (e) => setForm((f) => ({ ...f, [e.target.name]: e.target.value }));

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        name: form.name,
        cgpa: form.cgpa ? parseFloat(form.cgpa) : null,
        department: form.department || null,
        year: form.year ? parseInt(form.year, 10) : null,
        telegram_chat_id: form.telegram_chat_id || null,
      };
      const res = await api.put("/auth/me", payload);
      updateUser(res.data.user);
      toast.success("Profile updated");
    } catch (err) {
      toast.error(err.response?.data?.error || "Could not update profile");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Layout title="Profile">
      <div className="max-w-lg bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl p-6">
        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1">Full Name</label>
            <input
              name="name"
              value={form.name}
              onChange={handleChange}
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent"
            />
          </div>

          <div>
            <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1">Email</label>
            <input
              value={user?.email || ""}
              disabled
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 text-gray-500"
            />
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1">CGPA</label>
              <input
                name="cgpa"
                type="number"
                step="0.01"
                min="0"
                max="10"
                value={form.cgpa}
                onChange={handleChange}
                className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent"
              />
            </div>
            <div>
              <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1">Department</label>
              <input
                name="department"
                value={form.department}
                onChange={handleChange}
                className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent"
              />
            </div>
            <div>
              <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1">Year</label>
              <input
                name="year"
                type="number"
                value={form.year}
                onChange={handleChange}
                className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent"
              />
            </div>
          </div>

          <div>
            <label className="text-sm text-gray-500 dark:text-gray-400 block mb-1">
              Telegram Chat ID
            </label>
            <input
              name="telegram_chat_id"
              value={form.telegram_chat_id}
              onChange={handleChange}
              placeholder="Send /start to the bot to get this"
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-transparent"
            />
            <p className="text-xs text-gray-400 mt-1">
              Used to send you job alerts and deadline reminders via Telegram.
            </p>
          </div>

          <button
            type="submit"
            disabled={saving}
            className="bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium px-4 py-2.5 rounded-lg disabled:opacity-50"
          >
            {saving ? "Saving…" : "Save Changes"}
          </button>
        </form>
      </div>
    </Layout>
  );
}
