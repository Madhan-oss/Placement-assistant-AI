import { useEffect, useState } from "react";
import { Bell, Briefcase, AlarmClock, BarChart3, CheckCheck } from "lucide-react";
import Layout from "../components/Layout";
import api from "../services/api";

const TYPE_ICONS = {
  new_job: Briefcase,
  deadline_reminder: AlarmClock,
  weekly_report: BarChart3,
  status_update: CheckCheck,
};

export default function NotificationCenter() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.get("/notifications");
      setNotifications(res.data.notifications);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const markAllRead = async () => {
    await api.post("/notifications/read-all");
    load();
  };

  const markRead = async (id) => {
    await api.post(`/notifications/${id}/read`);
    setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  };

  return (
    <Layout title="Notification Center">
      <div className="flex justify-end mb-4">
        <button
          onClick={markAllRead}
          className="text-sm font-medium text-brand-600 dark:text-brand-400"
        >
          Mark all as read
        </button>
      </div>

      <div className="space-y-2">
        {loading ? (
          Array.from({ length: 4 }).map((_, i) => <div key={i} className="skeleton h-16 rounded-xl" />)
        ) : notifications.length === 0 ? (
          <div className="text-center text-gray-500 dark:text-gray-400 py-16">
            <Bell className="mx-auto mb-2 opacity-40" size={32} />
            No notifications yet.
          </div>
        ) : (
          notifications.map((n) => {
            const Icon = TYPE_ICONS[n.notification_type] || Bell;
            return (
              <button
                key={n.id}
                onClick={() => !n.is_read && markRead(n.id)}
                className={`w-full text-left flex items-start gap-3 p-4 rounded-xl border transition-colors ${
                  n.is_read
                    ? "border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900"
                    : "border-brand-200 dark:border-brand-800 bg-brand-50/50 dark:bg-brand-900/20"
                }`}
              >
                <div className="p-2 rounded-lg bg-brand-50 dark:bg-brand-900/30 text-brand-600 dark:text-brand-400">
                  <Icon size={16} />
                </div>
                <div className="flex-1">
                  <p className="text-sm whitespace-pre-line">{n.message}</p>
                  <p className="text-xs text-gray-400 mt-1">
                    {new Date(n.sent_time).toLocaleString()}
                  </p>
                </div>
                {!n.is_read && <span className="h-2 w-2 rounded-full bg-brand-500 mt-2" />}
              </button>
            );
          })
        )}
      </div>
    </Layout>
  );
}
