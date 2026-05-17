export default function StatCard({ icon, label, value, color = 'text-primary', bg = 'bg-cyan/20' }) {
  return (
    <div className="bg-white rounded-2xl shadow p-5 flex items-center gap-4">
      <div className={`${bg} p-3 rounded-xl text-2xl`}>{icon}</div>
      <div>
        <p className="text-gray-500 text-sm">{label}</p>
        <p className={`text-2xl font-bold ${color}`}>{value}</p>
      </div>
    </div>
  );
}
