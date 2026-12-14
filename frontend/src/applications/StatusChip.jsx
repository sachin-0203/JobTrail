import Chip from '../components/Chip.jsx'
import { STATUSES } from './constants.js'

export default function StatusChip({ status }) {
  return <Chip options={STATUSES} value={status} />
}
