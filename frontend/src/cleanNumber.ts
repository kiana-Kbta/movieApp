//cleans what was typed in a number field: "09" -> "9", and keeps it between 0 and max
export function cleanNumber(text: string, max = Infinity) {
  if (text === "") return "";
  return String(Math.min(max, Math.max(0, Number(text))));
}
