`timescale 1ns / 1ps
// Extended Hamming (13,8), even parity.
// Positions 1,2,4,8 are Hamming parity. Position 13 is overall parity.
// Position n appears at codeword[n-1].
module ecc_encoder (
    input  wire [7:0]  data_in,
    output reg  [12:0] codeword
);
    always @* begin
        codeword = 13'b0;
        // Place the eight data bits in non-power-of-two positions.
        codeword[2]  = data_in[0]; // position 3
        codeword[4]  = data_in[1]; // position 5
        codeword[5]  = data_in[2]; // position 6
        codeword[6]  = data_in[3]; // position 7
        codeword[8]  = data_in[4]; // position 9
        codeword[9]  = data_in[5]; // position 10
        codeword[10] = data_in[6]; // position 11
        codeword[11] = data_in[7]; // position 12

        // Each parity covers positions whose index contains its binary bit.
        codeword[0] = codeword[2] ^ codeword[4] ^ codeword[6] ^
                      codeword[8] ^ codeword[10];
        codeword[1] = codeword[2] ^ codeword[5] ^ codeword[6] ^
                      codeword[9] ^ codeword[10];
        codeword[3] = codeword[4] ^ codeword[5] ^ codeword[6] ^
                      codeword[11];
        codeword[7] = codeword[8] ^ codeword[9] ^ codeword[10] ^
                      codeword[11];

        // XOR of all 12 Hamming bits makes the complete word even parity.
        codeword[12] = ^codeword[11:0];
    end
endmodule
