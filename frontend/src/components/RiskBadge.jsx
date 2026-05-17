export default function RiskBadge({ level }) {
  const styles = {
    Emergency: 'bg-red-100 text-red-700 border-red-300',
    High: 'bg-orange-100 text-orange-700 border-orange-300',
    Medium: 'bg-yellow-100 text-yellow-700 border-yellow-300',
    Low: 'bg-green-100 text-green-700 border-green-300',
  };
  const dots = {
    Emergency: 'bg-red-500',
    High: 'bg-orange-500',
    Medium: 'bg-yellow-500',
    Low: 'bg-green-500',
  };
  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border ${styles[level] || styles.Low}`}>
      <span className={`w-2 h-2 rounded-full ${dots[level] || dots.Low}`}></span>
      {level}
    </span>
  );
}
