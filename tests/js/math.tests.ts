import { expect } from "chai";

import math from "../../src/js/shared/math";

describe("Math", () => {
    it("should re-export mathjs functions", () => {
        expect(math.multiply([1, 2, 3], math.transpose([4, 5, 6]))).to.be.equal(32);
        expect(
            math.det([
                [2, 1, 0],
                [0, 3, 1],
                [1, 0, 1],
            ]),
        ).to.be.closeTo(7, 1e-12);
        expect(math.round(1.23456, 3)).to.be.equal(1.235);
    });

    it("should calculate vector length, distance and angle", () => {
        expect(math.vlen([3, 4, 0])).to.be.equal(5);
        expect(math.vDist([1, 1, 1], [1, 1, 3])).to.be.equal(2);
        expect(math.angle([1, 0, 0], [0, 1, 0], "deg")).to.be.closeTo(90, 1e-12);
        expect(math.angleUpTo90([1, 0, 0], [-1, 1, 0], "deg")).to.be.closeTo(45, 1e-12);
    });

    it("should return the fractional part wrapped into [0, 1)", () => {
        expect(math.mod(1.25)).to.be.equal(0.25);
        expect(math.mod(-0.25)).to.be.equal(0.75);
        expect(math.mod(0.9999)).to.be.equal(0);
    });

    it("should treat floating point noise around integers as zero with zero tolerance", () => {
        [5e-16, -3e-16, 1 - 4e-16].forEach((value) => {
            expect(math.mod(value, 0)).to.be.equal(0);
        });
        expect(math.mod(1e-13, 0)).to.be.equal(1e-13);
    });
});
