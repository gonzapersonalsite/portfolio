import { describe, expect, it } from 'vitest'
import { itemAt } from './itemAt'

describe('itemAt', () => {
  it('returns the item an index holds, falsy ones included', () => {
    expect(itemAt(['a', 'b'], 1)).toBe('b')
    expect(itemAt([0, 1], 0)).toBe(0)
    expect(itemAt(['', 'x'], 0)).toBe('')
  })

  it.each([
    ['past the end', ['a'], 1],
    ['negative', ['a'], -1],
    ['not an integer', ['a', 'b'], 0.5],
    ['in an empty list', [], 0],
  ])('throws a RangeError naming the index and the length when it is %s', (_case, items, index) => {
    expect(() => itemAt(items, index)).toThrow(new RangeError(`No item at index ${index} of ${items.length}`))
  })
})
