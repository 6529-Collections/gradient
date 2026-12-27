// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { GradientGIF } from "../src/GradientGIF.sol";
import { GIFBase } from "./GIFBase.sol";

contract GIFTest is GIFBase {
    function testAllParts() public view {
        bytes memory recovered = new bytes(LENGTH);
        uint256 offset;
        for (uint256 i; i < 112; ++i) {
            bytes memory chunk = renderer.gifChunk(i);
            uint256 n = chunk.length;
            require(n == (i == 111 ? 13611 : 24575), "length");
            bytes memory runtime = renderer.gifPart(i).code;
            same(runtime, bytes.concat(hex"00", chunk), "prefix");
            assembly ("memory-safe") {
                mcopy(add(add(recovered, 32), offset), add(chunk, 32), n)
            }
            offset += n;
        }
        require(offset == LENGTH && sha256(recovered) == SHA256, "chunk reassembly");
    }

    function testFullImage() public view {
        // Budget applies to the renderer call, excluding the calling test's memory expansion.
        bytes memory image = renderer.metadata{ gas: 20_000_000 }(50, "image");
        require(image.length == LENGTH && sha256(image) == SHA256, "image");
    }

    function testCanonicalReturnEncoding() public view {
        bytes memory gif = vm.readFileBinary("../gradient-gif/050.gif");
        (bool ok, bytes memory data) =
            address(renderer).staticcall(abi.encodeCall(renderer.metadata, (50, "image")));
        require(ok, "image call");
        same(data, abi.encode(gif), "offset, length or padding");
    }

    function testMissingPartFailsClosed() public {
        vm.etch(renderer.gifPart(0), "");
        unavailable(0);
        require(renderer.gifChunk(1).length == CHUNK, "isolated recovery");
        same(renderer.metadata(51, "image"), svg(51), "isolated static artwork");
    }

    function testWrongStopPrefixFailsClosed() public {
        address target = renderer.gifPart(54);
        bytes memory runtime = target.code;
        runtime[0] = hex"01";
        vm.etch(target, runtime);
        unavailable(54);
    }

    function testWrongFinalByteFailsClosed() public {
        address target = renderer.gifPart(111);
        bytes memory runtime = target.code;
        runtime[runtime.length - 1] ^= hex"01";
        vm.etch(target, runtime);
        unavailable(111);
    }

    function testTruncationAndRestoration() public {
        address last = renderer.gifPart(111);
        bytes memory originalPart = last.code;
        vm.etch(last, new bytes(originalPart.length - 1));
        unavailable(111);
        vm.etch(last, originalPart);
        require(sha256(renderer.metadata(50, "image")) == SHA256);
    }

    function testSwappedChunksFailClosed() public {
        address first = renderer.gifPart(1);
        address second = renderer.gifPart(2);
        bytes memory a = first.code;
        vm.etch(first, second.code);
        vm.etch(second, a);
        unavailable(1);
    }

    function testFuzzInvalidPart(uint256 seed) public {
        uint256 i = seed < 112 ? seed + 112 : seed;
        bytes memory reason = abi.encodeWithSelector(GradientGIF.InvalidPart.selector, i);
        vm.expectRevert(reason);
        renderer.gifPart(i);
        vm.expectRevert(reason);
        renderer.gifChunk(i);
    }

    function unavailable(uint256 i) private {
        bytes memory reason = abi.encodeWithSelector(GradientGIF.PartUnavailable.selector, i);
        vm.expectRevert(reason);
        renderer.gifChunk(i);
        vm.expectRevert(reason);
        renderer.metadata(50, "image");
    }
}
