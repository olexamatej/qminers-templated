import assert from 'node:assert/strict'
import test from 'node:test'
import { resolveSplit } from '../src/lib/url.ts'

const segments = [{ name: 'train' }]

test('homepage opens the complete TRAIN dataset', () => {
  assert.equal(resolveSplit(undefined, segments), 'train')
})

test('historical public, validation, test and walk-forward links resolve to TRAIN', () => {
  for (const requested of ['train', 'public', 'validation', 'test', 'walk-forward']) {
    assert.equal(resolveSplit(requested, segments), 'train')
  }
})

test('unexpected historical segments cannot open a reserved-data view', () => {
  const legacy = [{ name: 'validation' }, { name: 'walk-forward' }]
  assert.equal(resolveSplit('validation', [...legacy, ...segments]), 'train')
  assert.equal(resolveSplit(undefined, legacy), undefined)
})

test('missing market data does not invent a TRAIN dataset', () => {
  assert.equal(resolveSplit(undefined, [{ name: 'train' }]), 'train')
  assert.equal(resolveSplit(undefined, []), undefined)
})
