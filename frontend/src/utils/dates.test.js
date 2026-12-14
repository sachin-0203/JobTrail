import { expect, test } from 'vitest'
import { formatDateAndTime, formatTime } from './dates.js'

test('formats a date with and without a time', () => {
  expect(formatDateAndTime('2030-02-08', '14:05:00')).toBe('8 Feb 2030, 2:05 pm')
  expect(formatDateAndTime('2030-12-31', null)).toBe('31 Dec 2030')
  expect(formatDateAndTime(null, null)).toBe('')
})

test('formats midnight and noon', () => {
  expect(formatTime('00:30:00')).toBe('12:30 am')
  expect(formatTime('12:00:00')).toBe('12:00 pm')
})
