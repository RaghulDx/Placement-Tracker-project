const LOGO_COLORS = [
  "#3450e0",
  "#0f8b6c",
  "#b8471f",
  "#7c3aed",
  "#c2185b",
  "#0277bd",
  "#8a4b00",
  "#1b5e20",
];

function logoColor(name) {
  let hash = 0;
  for (let i = 0; i < name.length; i++) hash = name.charCodeAt(i) + ((hash << 5) - hash);
  return LOGO_COLORS[Math.abs(hash) % LOGO_COLORS.length];
}

function initials(name) {
  const cleaned = name.replace(/\(.*?\)/g, "").trim();
  const words = cleaned.split(/\s+/).filter(Boolean);
  if (words.length === 1) return words[0].slice(0, 2).toUpperCase();
  return (words[0][0] + words[1][0]).toUpperCase();
}

export function companyLogoProps(name) {
  return { background: logoColor(name) };
}

export function companyInitials(name) {
  return initials(name);
}
