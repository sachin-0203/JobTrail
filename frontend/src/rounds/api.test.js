import { expect, test } from 'vitest'
import { moveId, roundToPayload } from './api.js'

test('moveId swaps a round with its neighbour', () => {
  const ids = [1, 2, 3]
  expect(moveId(ids, 1, -1)).toEqual([2, 1, 3])
  expect(moveId(ids, 1, 1)).toEqual([1, 3, 2])
  expect(ids).toEqual([1, 2, 3])
})

test('roundToPayload sends an empty date and time as null', () => {
  const form = new FormData()
  form.set('name', 'HR screening')
  form.set('date', '')
  form.set('time', '')
  expect(roundToPayload(form)).toEqual({ name: 'HR screening', date: null, time: null })
})
