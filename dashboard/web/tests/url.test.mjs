import assert from 'node:assert/strict'
import test from 'node:test'
import { resolveSplit } from '../src/lib/url.ts'

const segments = [{ name: 'train' }, { name: 'validation' }, { name: 'walk-forward' }]

test('homepage opens the current walk-forward results', () => {
  assert.equal(resolveSplit(undefined, segments), 'walk-forward')
})

test('explicit train and validation links remain selectable', () => {
  assert.equal(resolveSplit('train', segments), 'train')
  assert.equal(resolveSplit('validation', segments), 'validation')
})

test('locked or invalid split links fall back to available walk-forward results', () => {
  assert.equal(resolveSplit('test', segments), 'walk-forward')
})

test('datasets without walk-forward results keep their available default', () => {
  assert.equal(resolveSplit(undefined, [{ name: 'train' }]), 'train')
  assert.equal(resolveSplit(undefined, []), undefined)
})
