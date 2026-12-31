import { expect } from "chai";

import {
    flattenNestedObjects,
    flattenObject,
    mapObjectDeep,
    mergeTerminalNodes,
    sortKeysDeepForObject,
    sortKeysDeepForObjectWithExclude,
} from "../../src/js/shared/object";

describe("flattenObject", () => {
    it("serializes simple object", () => {
        const obj = {
            value: 1.0,
            name: "p-norm",
            degree: 2,
        };

        const expectedObj = { "p-norm:degree=2": 1 };
        expect(expectedObj).to.deep.equal(flattenObject(obj));
    });

    it("serialize complex object", () => {
        const obj = {
            value: 1.0,
            name: "p-norm",
            extraProp: {
                name: "zeta",
                value: 6,
                extraProp: {
                    name: "alpha",
                    value: 3,
                    veracity: 7,
                },
            },
        };

        const expectedObj = { "p-norm:zeta=6:alpha=3:veracity=7": 1 };
        expect(expectedObj).to.deep.equal(flattenObject(obj));
    });

    it("throws error for wrong object", () => {
        const obj = {
            value: 1.0,
            name: "p-norm",
            degree: 2,
            extraProperty: 1,
        };

        expect(() => {
            flattenObject(obj);
        }).to.throw();
    });
});

describe("mergeTerminalNodes", () => {
    it("merges terminal nodes containing an array of strings", () => {
        const treeStrings = {
            level1: {
                level2a: {
                    level3a: {
                        key1: ["a", "b", "c"],
                    },
                    level3b: {
                        key2: ["d", "e", "f"],
                    },
                },
            },
        };
        const merged = mergeTerminalNodes(treeStrings);
        expect(merged).to.have.members(["a", "b", "c", "d", "e", "f"]);
    });

    it("merges terminal nodes containing an array of objects", () => {
        const treeObjects = {
            level1: {
                level2a: {
                    level3a: {
                        key1: [{ path: "a" }, { path: "b" }, { path: "c" }],
                    },
                    level3b: {
                        key2: [{ path: "d" }, { path: "e" }, { path: "f" }],
                    },
                },
            },
        };
        const merged = mergeTerminalNodes(treeObjects);
        expect(merged).to.have.length(6);
        expect(merged.map((o) => o.path)).to.have.members(["a", "b", "c", "d", "e", "f"]);
    });

    it("should only merge objects", () => {
        const array = [{ path: "a" }, { path: "b" }, { path: "c" }];
        // @ts-ignore
        const merged = mergeTerminalNodes(array);
        expect(merged).to.have.deep.members(array);
    });
});

describe("flattenNestedObjects", () => {
    it("should flatten 2-level nested structure using item names as keys", () => {
        const nested = {
            metals: {
                item1: { name: "iron", value: 1 },
                item2: { name: "copper", value: 2 },
            },
            gases: {
                item3: { name: "oxygen", value: 3 },
            },
        };

        const result = flattenNestedObjects(nested);

        expect(result).to.deep.equal({
            iron: { name: "iron", value: 1 },
            copper: { name: "copper", value: 2 },
            oxygen: { name: "oxygen", value: 3 },
        });
    });

    it("should filter items when filterFunction is provided", () => {
        const nested = {
            materials: {
                item1: { name: "silicon", type: "semiconductor", active: true },
                item2: { name: "glass", type: "insulator", active: false },
            },
            metals: {
                item3: { name: "gold", type: "conductor", active: true },
            },
        };

        const result = flattenNestedObjects(nested, (item: any) => item.active === true);

        expect(result).to.deep.equal({
            silicon: { name: "silicon", type: "semiconductor", active: true },
            gold: { name: "gold", type: "conductor", active: true },
        });
    });

    it("should handle empty nested structure", () => {
        const nested = {};
        const result = flattenNestedObjects(nested);
        expect(result).to.deep.equal({});
    });
});

describe("sortKeysDeepForObject", () => {
    it("sorts object keys alphabetically", () => {
        const obj = { a: 1, c: 3, b: 2 };
        const expectedObj = { a: 1, b: 2, c: 3 };

        const result = sortKeysDeepForObject(obj);
        expect(result).to.deep.equal(expectedObj);
    });
});

describe("sortKeysDeepForObjectWithExclude", () => {
    it("sorts object keys with excluded keys first", () => {
        const obj = { a: 1, c: 3, b: 2 };
        const excludeKeys = ["b"];
        const expectedObj = { b: 2, a: 1, c: 3 };

        const result = sortKeysDeepForObjectWithExclude(obj, excludeKeys);
        expect(result).to.deep.equal(expectedObj);
    });

    it("sorts nested objects with excluded keys first at each level", () => {
        const obj = {
            y: { d: 5, e: 7, f: 9 },
            x: { a: 1, c: 3, b: 2 },
        };
        const expectedObj = {
            x: { a: 1, b: 2, c: 3 },
            y: { f: 9, d: 5, e: 7 },
        };

        const result = sortKeysDeepForObjectWithExclude(obj, ["f"]);
        expect(result).to.deep.equal(expectedObj);
    });
});

describe("mapObjectDeep", () => {
    it("returns primitives and null unchanged", () => {
        expect(mapObjectDeep(42, () => undefined)).to.equal(42);
        expect(mapObjectDeep("hello", () => undefined)).to.equal("hello");
        expect(mapObjectDeep(null, () => undefined)).to.equal(null);
        expect(mapObjectDeep(undefined, () => undefined)).to.equal(undefined);
    });

    it("traverses arrays inside objects and maps nested nodes", () => {
        const input = { items: [{ val: 1 }, { val: 2 }] };
        const result = mapObjectDeep(input, (node: any) => {
            if (node.val !== undefined) return { val: node.val * 10 };
        });
        expect(result).to.deep.equal({ items: [{ val: 10 }, { val: 20 }] });
    });

    it("recursively maps nested plain objects", () => {
        const input = { a: { b: { val: "original" } } };
        const result = mapObjectDeep(input, (node: any) => {
            if (node.val === "original") return { val: "replaced" };
        });
        expect(result).to.deep.equal({ a: { b: { val: "replaced" } } });
    });

    it("does not recurse into class instances", () => {
        const date = new Date("2026-01-01");
        const input = { created: date };
        const result = mapObjectDeep(input, () => undefined);
        expect(result.created).to.equal(date);
    });

    it("resolves $ref-style variables (real-world use case)", () => {
        const input = {
            a: { val: "$ref.x" },
            b: [{ val: "$ref.y" }],
        };
        const result = mapObjectDeep(input, (node: any) => {
            if (typeof node.val === "string" && node.val.startsWith("$ref.")) {
                return { ...node, val: "resolved" };
            }
        });
        expect(result).to.deep.equal({
            a: { val: "resolved" },
            b: [{ val: "resolved" }],
        });
    });
});
