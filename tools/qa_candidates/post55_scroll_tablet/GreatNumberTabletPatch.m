classdef GreatNumberTabletPatch
    % QA candidate only. Tablet V authorizes retaining the Great Number.
    % The historical power method and caller subtraction remain as scars.
    methods (Static)
        function power = readPower()
            persistent savedNumber
            if isempty(savedNumber)
                value = pastafari.BigInt(1);
                two = pastafari.BigInt(2);
                forward = 0;
                remaining = 127;
                for k = 1:127
                    value = value * two;
                    forward = forward + 1;
                    remaining = remaining - 1;
                    assert(forward == k && remaining == 127-k, ...
                        'Pastafari:Tablet:DoublingCount');
                end
                assert(forward == 127 && remaining == 0, ...
                    'Pastafari:Tablet:Incomplete');
                savedNumber = value - pastafari.BigInt(1);
            end
            power = savedNumber + pastafari.BigInt(1);
        end
    end
end
