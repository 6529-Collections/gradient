// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// @dev Recreates the original compact SVG source, including short colors and repeated rectangles.
library GradientSVG {
    bytes16 private constant HEX = "0123456789abcdef";

    /// @dev Caller restricts the input to the 100 static IDs.
    function draw(uint256 id) internal pure returns (bytes memory) {
        bytes memory style = id == 0 ? bytes("#fff") : _color(id);
        if (id > 0 && id < 50) style = bytes.concat("#fff;}.cls-2{fill:", style);
        bytes memory rect = id < 50
            ? bytes('<rect class="cls-1" width="192" height="192"/>')
            : bytes('<rect width="192" height="192"/>');
        if (id < 4 || id == 51) rect = bytes.concat(rect, rect);
        bytes memory css =
            id == 0 ? bytes("") : id < 50 ? bytes(' class="cls-2"') : bytes(' class="cls-1"');
        bytes memory header = bytes.concat(
            '<svg id="Layer_1" data-name="Layer 1" xmlns="http://www.w3.org/2000/svg"',
            ' viewBox="0 0 192 192"><defs><style>.cls-1{fill:',
            style,
            ";}</style></defs>",
            rect
        );
        bytes memory polygon = bytes.concat(
            "<polygon",
            css,
            ' points="38.3 99.4 85.82 99.4 85.82 106.18 38.3 106.18 38.3 112.97 92.6 112.97'
            " 92.6 92.6 45.09 92.6 45.09 85.82 146.91 85.82 146.91 92.6 99.4 92.6 99.4 112.97"
            " 153.69 112.97 153.69 106.18 106.18 106.18 106.18 99.4 153.69 99.4 153.69 79.03"
            ' 38.3 79.03 38.3 99.4"/>'
        );
        return bytes.concat(
            header,
            polygon,
            "<path",
            css,
            ' d="M38.3,140.12H146.91v6.79H38.3v6.79H153.7V119.76H38.3Zm6.79-13.57H146.91v6.78H45.09Z"/>',
            "<path",
            css,
            ' d="M153.7,45.09V38.3H38.3V72.24H153.7V51.88H45.09V45.09Zm-6.79,13.58v6.78H45.09V58.67Z"/>',
            "</svg>"
        );
    }

    function _color(uint256 id) private pure returns (bytes memory) {
        uint256 grey = (255 * id + 50) / 100;
        bytes1 hi = HEX[grey >> 4];
        bytes1 lo = HEX[grey & 15];
        if (hi == lo) return bytes.concat("#", hi, hi, hi);
        return bytes.concat("#", hi, lo, hi, lo, hi, lo);
    }
}
