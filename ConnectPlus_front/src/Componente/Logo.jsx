// Logo da ConnectPlus (um "+" dentro de um quadrado arredondado).
export default function Logo({ tamanho = 36 }) {
  return (
    <svg width={tamanho} height={tamanho} viewBox="0 0 36 36" role="img" aria-label="ConnectPlus">
      <rect width="36" height="36" rx="10" fill="#FF5A36" />
      <path d="M18 10V26M10 18H26" stroke="#11142B" strokeWidth="4" strokeLinecap="round" />
    </svg>
  );
}
