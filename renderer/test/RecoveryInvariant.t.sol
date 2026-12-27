// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { GradientGIF } from "../src/GradientGIF.sol";
import { GradientRenderer } from "../src/GradientRenderer.sol";
import { Vm } from "./Base.sol";
import { GIFBase } from "./GIFBase.sol";

/// @dev Model a local node with inconsistent bytecode. Only this test double has write access.
contract PartModel {
    Vm private constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    GradientRenderer private immutable renderer;
    uint256 public selected;
    mapping(uint256 => bool) public damaged;

    constructor(GradientRenderer reader) {
        renderer = reader;
    }

    // Toggling the same part twice restores the original runtime.
    function toggle(uint8 seed) external {
        uint256 i = seed % 112;
        address target = renderer.gifPart(i);
        bytes memory code = target.code;
        code[code.length - 1] ^= hex"01";
        vm.etch(target, code);
        damaged[i] = !damaged[i];
        selected = i;
    }

    function select(uint8 seed) external {
        selected = seed % 112;
    }
}

contract RecoveryInvariantTest is GIFBase {
    PartModel private model;
    bytes32 private initialJson;

    function setUp() public override {
        super.setUp();
        model = new PartModel(renderer);
        initialJson = keccak256(bytes(renderer.tokenJSON(50)));
    }

    function targetContracts() public view returns (address[] memory targets) {
        targets = new address[](1);
        targets[0] = address(model);
    }

    // Foundry probes these optional filters. Empty dynamic arrays share the same ABI encoding.
    function targetSelectors() external pure returns (address[] memory) {
        return new address[](0);
    }

    function excludeSelectors() external pure returns (address[] memory) {
        return new address[](0);
    }

    function targetArtifactSelectors() external pure returns (address[] memory) {
        return new address[](0);
    }

    function targetArtifacts() external pure returns (address[] memory) {
        return new address[](0);
    }

    function excludeArtifacts() external pure returns (address[] memory) {
        return new address[](0);
    }

    function targetSenders() external pure returns (address[] memory) {
        return new address[](0);
    }

    function excludeSenders() external pure returns (address[] memory) {
        return new address[](0);
    }

    function excludeContracts() external pure returns (address[] memory) {
        return new address[](0);
    }

    function targetInterfaces() external pure returns (address[] memory) {
        return new address[](0);
    }

    function invariant_onlyOriginalChunksAreReadable() public view {
        require(keccak256(bytes(renderer.tokenJSON(50))) == initialJson, "metadata changed");
        uint256 i = model.selected();
        (bool ok, bytes memory result) =
            address(renderer).staticcall(abi.encodeCall(renderer.gifChunk, (i)));
        require(ok != model.damaged(i), "part status");
        if (ok) {
            bytes memory payload = abi.decode(result, (bytes));
            require(
                keccak256(bytes.concat(hex"00", payload)) == renderer.gifPart(i).codehash,
                "different content"
            );
        } else {
            same(
                result,
                abi.encodeWithSelector(GradientGIF.PartUnavailable.selector, i),
                "unexpected failure"
            );
        }
    }
}
