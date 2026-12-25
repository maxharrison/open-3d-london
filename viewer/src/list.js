import { BufferAttribute } from 'three';

// Numbers in a typed array that grows. Plain lists of a whole cell would fill the memory of the worker.
export class List {
  length = 0;
  constructor(Type) { this.array = new Type(4096); }
  push(...values) {
    if (this.length + values.length > this.array.length) {
      const larger = new this.array.constructor(2 * this.array.length);
      larger.set(this.array);
      this.array = larger;
    }
    for (const value of values) this.array[this.length++] = value;
  }
  attribute(size, normalized) { return new BufferAttribute(this.array.slice(0, this.length), size, normalized); }
}
