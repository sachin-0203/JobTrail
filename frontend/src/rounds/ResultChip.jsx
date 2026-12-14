import Chip from '../components/Chip.jsx'
import { RESULTS } from './constants.js'

export default function ResultChip({ result }) {
  return <Chip options={RESULTS} value={result} />
}
