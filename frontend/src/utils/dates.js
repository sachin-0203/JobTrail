// The API sends dates as 'YYYY-MM-DD' and times as 'HH:MM:SS'. Both are shown as
// given, without any timezone conversion.
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

export function formatDate(date) {
  const [year, month, day] = date.split('-')
  return `${Number(day)} ${MONTHS[month - 1]} ${year}`
}

export function formatTime(time) {
  const [hours, minutes] = time.split(':')
  return `${hours % 12 || 12}:${minutes} ${hours < 12 ? 'am' : 'pm'}`
}

export function formatDateAndTime(date, time) {
  if (!date) return ''
  return time ? `${formatDate(date)}, ${formatTime(time)}` : formatDate(date)
}
