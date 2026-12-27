// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { GradientSVG } from "./GradientSVG.sol";
import { GradientGIF } from "./GradientGIF.sol";

interface IERC8048Metadata {
    event MetadataSet(uint256 indexed tokenId, string indexed indexedKey, string key, bytes value);

    function metadata(uint256 tokenId, string calldata key) external view returns (bytes memory);
}

/// @notice Fixed edition renderer for 6529 Gradient, Ethereum IDs 0 through 100.
/// @dev Reads no NFT state. The ID domain is the original issuance, even after a burn.
///      No writes or metadata mutations. The GIF requires its 112 bytecode parts on this chain.
contract GradientRenderer is IERC8048Metadata {
    error InvalidToken(uint256 id);

    bytes16 private constant HEX = "0123456789abcdef";
    uint256 private constant MOVING = 50;

    /// @notice ERC-4804 method resolution for web3://<renderer>/tokenJSON/<id>.
    function resolveMode() external pure returns (bytes32) {
        return "auto";
    }

    function supportsInterface(bytes4 interfaceId) external pure returns (bool) {
        return interfaceId == 0x01ffc9a7 || interfaceId == type(IERC8048Metadata).interfaceId;
    }

    /// @notice ERC-8493 display document. The image resolves on the renderer itself.
    function tokenJSON(uint256 id) external view returns (string memory) {
        return string.concat(
            _prefix(id),
            _svgLink(id),
            ', "metadata_contract": "',
            _self(),
            '", "image": "onchain:image/',
            id == MOVING ? "gif" : "svg+xml",
            '"}'
        );
    }

    /// @notice Original metadata byte for byte, including the historical gateway URLs.
    function originalJSON(uint256 id) external pure returns (string memory) {
        return string.concat(
            _prefix(id),
            _svgLink(id),
            ', "image": "https://6529.mypinata.cloud/ipfs/',
            id == MOVING
                ? "QmSfknBD83WJZKM8eywGU3h8Y8VqpKLpTxJqCQVCQCMgxa/050.gif"
                : string.concat(
                    "QmU2W7HPGBo1sKdUdvpUBoCbPSeCLtcPTv1ykSMPVrDDJJ/", _decimal(id, true), ".png"
                ),
            '"}'
        );
    }

    /// @notice ERC-8048 image bytes. Only the exact key "image" is set.
    function metadata(uint256 tokenId, string calldata key)
        external
        view
        override
        returns (bytes memory)
    {
        if (tokenId > 100) revert InvalidToken(tokenId);
        if (bytes(key).length != 5 || keccak256(bytes(key)) != keccak256("image")) return "";
        if (tokenId == MOVING) {
            // Terminal ABI return avoids copying the 2.74 MB buffer a second time.
            GradientGIF.returnImage();
        }
        return GradientSVG.draw(tokenId);
    }

    /// @notice Address in the original ordered manifest, zero-based (0..111).
    function gifPart(uint256 index) external pure returns (address) {
        return GradientGIF.part(index);
    }

    /// @notice Verified payload of one part, without the leading STOP byte.
    function gifChunk(uint256 index) external view returns (bytes memory) {
        return GradientGIF.chunk(index);
    }

    function _prefix(uint256 id) private pure returns (string memory) {
        if (id > 100) revert InvalidToken(id);
        return string.concat(
            '{"platform": "6529", "collection_name": "6529 Gradient", "name": "6529 Gradient #',
            _decimal(id, false),
            '", "external_url": "https://6529.io/collection", "description": "", "attributes": ['
            '{"trait_type": "6529 Gradient", "value": "All 6529 Gradient"}, '
            '{"trait_type": "6529 Gradient", "value": "Background: ',
            id == MOVING ? "Black and White" : id < MOVING ? "White" : "Black",
            '"}, {"trait_type": "6529 Gradient", "value": "Moving: ',
            id == MOVING ? "Yes" : "No",
            '"}]'
        );
    }

    function _svgLink(uint256 id) private pure returns (string memory) {
        if (id == MOVING) return "";
        return string.concat(
            ', "svg": "https://6529.mypinata.cloud/ipfs/QmZi7smg9R38VuRmqXzSzPjWS5QBs4hC6nkVvm4S37i936/',
            _decimal(id, true),
            '.svg"'
        );
    }

    function _decimal(uint256 id, bool padded) private pure returns (string memory) {
        if (id == 100) return "100";
        bytes1 last = HEX[id % 10];
        if (padded) return string(bytes.concat("0", HEX[id / 10], last));
        if (id < 10) return string(bytes.concat(last));
        return string(bytes.concat(HEX[id / 10], last));
    }

    function _self() private view returns (string memory) {
        uint160 value = uint160(address(this));
        bytes memory buf = new bytes(42);
        buf[0] = "0";
        buf[1] = "x";
        for (uint256 pos = 41; pos > 1; --pos) {
            buf[pos] = HEX[value & 15];
            value >>= 4;
        }
        return string(buf);
    }
}
