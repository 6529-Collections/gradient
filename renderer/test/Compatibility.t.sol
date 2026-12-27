// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { Base } from "./Base.sol";
import { RenderCompatibilityTest as Sample } from "../src/RenderCompatibilityTest.sol";

contract CompatibilityTest is Base {
    Sample private sample;

    function setUp() public override {
        super.setUp();
        sample = new Sample(address(renderer));
    }

    function testNeutralDocuments() public view {
        same(bytes(sample.name()), bytes("Render Compatibility Test"), "collection");
        require(sample.totalSupply() == 2 && sample.balanceOf(address(this)) == 2);
        require(sample.resolveMode() == "auto" && sample.renderer() == address(renderer));
        require(sample.supportsInterface(0x80ac58cd) && sample.supportsInterface(0xb45a3c0e));
        require(sample.supportsInterface(0x5b5e139f) && sample.supportsInterface(0x01ffc9a7));
        require(!sample.supportsInterface(0xffffffff));
        for (uint256 id = 49; id <= 50; ++id) {
            require(sample.ownerOf(id) == address(this) && sample.locked(id));
            require(sample.getApproved(id) == address(0));
            same(
                bytes(sample.tokenURI(id)),
                bytes(
                    string.concat(
                        "web3://",
                        vm.toLowercase(vm.toString(address(sample))),
                        "/tokenJSON/",
                        vm.toString(id)
                    )
                ),
                "URI"
            );
            string memory doc = sample.tokenJSON(id);
            same(
                bytes(vm.parseJsonString(doc, ".name")),
                bytes(id == 49 ? "Static Display Test" : "Animated Display Test"),
                "title"
            );
            same(
                bytes(vm.parseJsonString(doc, ".metadata_contract")),
                bytes(vm.toLowercase(vm.toString(address(renderer)))),
                "address"
            );
            same(
                bytes(vm.parseJsonString(doc, ".image")),
                bytes(id == 49 ? "onchain:image/svg+xml" : "onchain:image/gif"),
                "mime"
            );
        }
    }

    function testAddressRulesAndCollectionURI() public {
        bytes memory reason = abi.encodeWithSelector(Sample.InvalidAddress.selector);
        vm.expectRevert(reason);
        new Sample(address(0));
        vm.expectRevert(reason);
        sample.balanceOf(address(0));
        require(sample.balanceOf(address(1)) == 0);
        string memory prefix = "data:application/json;base64,";
        bytes memory uri = bytes(sample.contractURI());
        require(uri.length > bytes(prefix).length);
        for (uint256 i; i < bytes(prefix).length; ++i) {
            require(uri[i] == bytes(prefix)[i]);
        }
    }

    function testRetireAnimationFirst() public {
        sample.burn(50);
        invalid(50);
        require(sample.balanceOf(address(this)) == 1 && sample.locked(49));
        same(renderer.metadata(49, "image"), svg(49), "independent reader");
        sample.burn(49);
        require(sample.totalSupply() == 0);
    }

    function testFuzzLocked(uint8 seed, address other) public {
        uint256 id = 49 + (seed % 2);
        bytes memory reason = abi.encodeWithSelector(Sample.Nontransferable.selector);
        vm.expectRevert(reason);
        sample.transferFrom(address(this), other, id);
        vm.expectRevert(reason);
        sample.safeTransferFrom(address(this), other, id);
        vm.expectRevert(reason);
        sample.safeTransferFrom(address(this), other, id, "");
        vm.expectRevert(reason);
        sample.approve(other, id);
        vm.expectRevert(reason);
        sample.setApprovalForAll(other, true);
        require(
            sample.ownerOf(id) == address(this) && !sample.isApprovedForAll(address(this), other)
        );
    }

    function testRetirement() public {
        vm.expectRevert(abi.encodeWithSelector(Sample.NotHolder.selector));
        vm.prank(address(123));
        sample.burn(49);
        sample.burn(49);
        require(sample.totalSupply() == 1 && sample.ownerOf(50) == address(this));
        invalid(49);
        sample.burn(50);
        require(sample.totalSupply() == 0 && sample.balanceOf(address(this)) == 0);
        invalid(50);
    }

    function testFuzzUnknown(uint256 id) public {
        if (id != 49 && id != 50) invalid(id);
    }

    function invalid(uint256 id) private {
        bytes memory reason = abi.encodeWithSelector(Sample.UnknownSample.selector);
        vm.expectRevert(reason);
        sample.ownerOf(id);
        vm.expectRevert(reason);
        sample.locked(id);
        vm.expectRevert(reason);
        sample.getApproved(id);
        vm.expectRevert(reason);
        sample.tokenURI(id);
        vm.expectRevert(reason);
        sample.tokenJSON(id);
        vm.expectRevert(reason);
        sample.burn(id);
    }
}
