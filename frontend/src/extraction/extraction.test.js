import { expect, test } from 'vitest'
import { extractErrorMessage, roundsToPayload } from './api.js'
import { checkImage, getPastedImage } from './imageFile.js'

test('checkImage allows PNG, JPG and WebP up to 5 MB', () => {
  const limit = 5 * 1024 * 1024
  expect(checkImage({ type: 'image/png', size: limit })).toBeNull()
  expect(checkImage({ type: 'image/png', size: limit + 1 })).toMatch('too large')
  expect(checkImage({ type: 'image/gif', size: 10 })).toMatch('PNG, JPG or WebP')
  expect(checkImage({ type: 'application/pdf', size: 10 })).toMatch('PNG, JPG or WebP')
})

test('getPastedImage takes an image but leaves pasted text alone', () => {
  const image = { type: 'image/png' }
  expect(getPastedImage({ getData: () => '', files: [image] })).toBe(image)
  expect(getPastedImage({ getData: () => 'hello', files: [image] })).toBeNull()
  expect(getPastedImage({ getData: () => '', files: [] })).toBeNull()
})

test('extractErrorMessage reads field errors and plain errors', () => {
  expect(extractErrorMessage({ status: 400, data: { image: ['Too large.'] } })).toBe('Too large.')
  expect(extractErrorMessage({ status: 504, data: {}, message: 'Too slow.' })).toBe('Too slow.')
})

test('roundsToPayload drops the key and sends empty dates as null', () => {
  const round = { key: 1, name: 'HR', date: '', time: '', result: 'not_scheduled' }
  expect(roundsToPayload([round])).toEqual([
    { name: 'HR', date: null, time: null, result: 'not_scheduled' },
  ])
})
