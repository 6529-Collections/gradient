// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { GradientRenderer } from "../src/GradientRenderer.sol";
import { Base } from "./Base.sol";

contract RendererTest is Base {
    function testStandardsAndSize() public view {
        require(
            address(renderer).code.length > 0 && address(renderer).code.length <= 24576, "EIP-170"
        );
        require(renderer.supportsInterface(0x01ffc9a7), "ERC-165");
        require(renderer.supportsInterface(0xdf670be1), "ERC-8048");
        require(!renderer.supportsInterface(0xffffffff), "ERC-165 invalid");
        require(!renderer.supportsInterface(0x80ac58cd), "not ERC-721");
        require(renderer.resolveMode() == "auto", "ERC-4804 auto");
    }

    function testEntireCollection() public view {
        for (uint256 id; id <= 100; ++id) {
            bytes memory archive = original(id);
            string memory label = vm.toString(id);
            same(bytes(renderer.originalJSON(id)), archive, string.concat("archive ", label));
            // Compare every field, preserving all historical traits, spacing and case.
            string memory url = vm.parseJsonString(string(archive), ".image");
            string memory expected = vm.replace(
                string(archive),
                string.concat('"image": "', url, '"'),
                string.concat(
                    '"metadata_contract": "',
                    vm.toLowercase(vm.toString(address(renderer))),
                    '", "image": "onchain:image/',
                    id == 50 ? "gif" : "svg+xml",
                    '"'
                )
            );
            same(bytes(renderer.tokenJSON(id)), bytes(expected), string.concat("metadata ", label));
            if (id != 50) {
                same(renderer.metadata(id, "image"), svg(id), string.concat("svg ", label));
            }
        }
    }

    function testMetadataAddressPreservesLeadingZeros() public {
        address target = address(0xBA11);
        vm.etch(target, address(renderer).code);
        string memory metadata = GradientRenderer(target).tokenJSON(50);
        require(
            keccak256(bytes(vm.parseJsonString(metadata, ".metadata_contract")))
                == keccak256("0x000000000000000000000000000000000000ba11"),
            "address"
        );
    }

    function testRejectsEtherAndUnknownSelectors() public {
        (bool accepted,) = address(renderer).call{ value: 1 }("");
        require(!accepted, "ether");
        (accepted,) =
            address(renderer).call(abi.encodeWithSignature("setURI(uint256,string)", 1, "x"));
        require(!accepted, "selector");
        (accepted,) = address(renderer).call{ value: 1 }(abi.encodeCall(renderer.tokenJSON, (1)));
        require(!accepted, "payable read");
    }

    function testFuzzInterface(bytes4 candidate) public view {
        require(
            renderer.supportsInterface(candidate)
                == (candidate == 0x01ffc9a7 || candidate == 0xdf670be1),
            "interface"
        );
    }

    function testFuzzCallerIndependence(uint8 seed, address caller) public {
        uint256 id = uint256(seed) % 101;
        bytes memory expected = original(id);
        vm.prank(caller);
        same(bytes(renderer.originalJSON(id)), expected, "archive varies by caller");
        string memory current = renderer.tokenJSON(id);
        vm.prank(caller);
        same(bytes(renderer.tokenJSON(id)), bytes(current), "metadata varies by caller");
        if (id == 50) return;
        expected = svg(id);
        vm.prank(caller);
        same(renderer.metadata(id, "image"), expected, "image varies by caller");
    }

    function testFuzzInvalidId(uint256 seed) public {
        uint256 id = seed < 101 ? seed + 101 : seed;
        bytes memory reason = abi.encodeWithSelector(GradientRenderer.InvalidToken.selector, id);
        vm.expectRevert(reason);
        renderer.metadata(id, "image");
        vm.expectRevert(reason);
        renderer.tokenJSON(id);
        vm.expectRevert(reason);
        renderer.originalJSON(id);
    }

    function testFuzzUnsetKeys(uint8 seed, string calldata key) public view {
        if (keccak256(bytes(key)) != keccak256("image")) {
            require(renderer.metadata(uint256(seed) % 101, key).length == 0, "unset key");
        }
    }

    function testUnsetKeysEvenWhenGifIsAbsent() public view {
        require(renderer.metadata(50, "").length == 0, "empty");
        require(renderer.metadata(50, "Image").length == 0, "case");
        require(renderer.metadata(50, "image\x00").length == 0, "trailing byte");
        require(renderer.metadata(50, "metadata_uri").length == 0, "unset");
    }
}
