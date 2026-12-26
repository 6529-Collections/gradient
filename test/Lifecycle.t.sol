// SPDX-License-Identifier: MIT
pragma solidity 0.8.4;

import { Base, Gradient6529 } from "./Base.sol";

// Model only the actors and transitions generated here. A zero holder means burned.
contract Handler is Base {
    address[101] public holder;
    address[101] public approval;
    uint256 public burned;
    mapping(address => uint256) public balance;

    constructor(Gradient6529 collection) {
        nft = collection;
        for (uint256 i; i < 101; i++) {
            holder[i] = FIRST;
        }
        balance[FIRST] = 101;
    }

    function step(uint8 seed, uint8 action, uint8 destination) external {
        uint256 id = seed % 101;
        address from = holder[id];
        if (from == address(0)) return;
        address[3] memory actors = [FIRST, BOB, CAROL];
        address to = actors[destination % 3];
        if (action % 4 == 0) {
            approval[id] = to == from ? address(0) : to;
            vm.prank(from);
            nft.approve(approval[id], id);
        } else {
            address caller = approval[id] == address(0) ? from : approval[id];
            vm.prank(caller);
            if (action % 4 == 1) {
                nft.burn(id);
                to = address(0);
                burned++;
            } else {
                if (action % 4 == 2) nft.transferFrom(from, to, id);
                else nft.safeTransferFrom(from, to, id);
                balance[to]++;
            }
            balance[from]--;
            holder[id] = to;
            approval[id] = address(0);
        }
        check(id);
    }

    function check(uint256 id) public view {
        if (holder[id] == address(0)) {
            (bool ok, bytes memory result) =
                address(nft).staticcall(abi.encodeWithSelector(nft.ownerOf.selector, id));
            require(
                !ok
                    && keccak256(result)
                        == keccak256(
                            abi.encodeWithSignature(
                                "Error(string)", "ERC721: owner query for nonexistent token"
                            )
                        )
            );
        } else {
            require(nft.ownerOf(id) == holder[id], "holder");
            require(nft.getApproved(id) == approval[id], "approval");
        }
    }
}

contract LifecycleTest is Base {
    struct FuzzSelector {
        address addr;
        bytes4[] selectors;
    }
    Handler internal model;

    function setUp() public override {
        super.setUp();
        model = new Handler(nft);
    }

    function targetContracts() external view returns (address[] memory targets) {
        targets = new address[](1);
        targets[0] = address(model);
    }

    function targetSelectors() external view returns (FuzzSelector[] memory targets) {
        targets = new FuzzSelector[](1);
        bytes4[] memory methods = new bytes4[](1);
        methods[0] = model.step.selector;
        targets[0] = FuzzSelector(address(model), methods);
    }

    // Foundry probes these optional filters. Every empty dynamic array has the same ABI encoding.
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

    function excludeSelectors() external pure returns (address[] memory) {
        return new address[](0);
    }

    function invariant_BalancesAndBurns() public view {
        uint256 total = model.burned();
        address[3] memory actors = [FIRST, BOB, CAROL];
        for (uint256 i; i < actors.length; i++) {
            uint256 count = nft.balanceOf(actors[i]);
            require(count == model.balance(actors[i]), "balance");
            total += count;
        }
        require(total == 101 && nft.owner() == address(this), "supply or admin");
    }

    function afterInvariant() public view {
        for (uint256 i; i < 101; i++) {
            model.check(i);
        }
    }
}
