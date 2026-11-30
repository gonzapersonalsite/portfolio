// Reads an item the caller knows the index holds. A miss is a bug in the caller, so it throws
// instead of letting undefined travel on (#typing-does-not-check-indexed-access-or-type-aware-lint).
export const itemAt = <T>(items: readonly T[], index: number): T => {
  const item = items[index]
  if (item === undefined) throw new RangeError(`No item at index ${index} of ${items.length}`)
  return item
}
