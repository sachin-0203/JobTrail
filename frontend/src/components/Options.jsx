// The <option> elements of a select, from a list of { value, label }.
export default function Options({ options }) {
  return options.map(({ value, label }) => (
    <option key={value} value={value}>
      {label}
    </option>
  ))
}
