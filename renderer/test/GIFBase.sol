// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { Base } from "./Base.sol";

/// @dev Recompute mainnet addresses independently, then install matching runtime on the test EVM.
abstract contract GIFBase is Base {
    bytes32 internal constant SHA256 =
        0x4dd234cbbf86852b983e05b9fc21caf0d12be2699d558d1cdfb89bbb81f5d2f2;
    address private constant FACTORY = 0x4e59b44847b379578588920cA78FbF26c0B4956C;
    uint256 internal constant CHUNK = 24575;
    uint256 internal constant LENGTH = 2741436;

    function setUp() public virtual override {
        super.setUp();
        bytes memory gif = vm.readFileBinary("../gradient-gif/050.gif");
        require(gif.length == LENGTH && sha256(gif) == SHA256, "GIF fixture");
        for (uint256 index; index < 112; ++index) {
            uint256 offset = index * CHUNK;
            uint256 n = gif.length - offset;
            if (n > CHUNK) n = CHUNK;
            bytes memory runtime = new bytes(n + 1);
            assembly ("memory-safe") {
                mcopy(add(runtime, 33), add(add(gif, 32), offset), n)
            }
            bytes32 salt = keccak256(
                bytes(
                    string.concat(
                        "6529 Gradient #50:",
                        "4dd234cbbf86852b983e05b9fc21caf0d12be2699d558d1cdfb89bbb81f5d2f2:",
                        vm.toString(index)
                    )
                )
            );
            // The largest runtime is 24,576 bytes, so the PUSH2 operand fits.
            bytes2 size = index == 111 ? bytes2(0x352c) : bytes2(0x6000);
            bytes32 initHash = keccak256(bytes.concat(hex"61", size, hex"80600a5f395ff3", runtime));
            address expected = address(
                uint160(uint256(keccak256(abi.encodePacked(hex"ff", FACTORY, salt, initHash))))
            );
            require(renderer.gifPart(index) == expected, "CREATE2 manifest mismatch");
            vm.etch(expected, runtime);
        }
    }
}
