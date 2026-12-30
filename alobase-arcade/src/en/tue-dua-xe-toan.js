window.EN = { w: {
'Tuệ đua xe toán học': "Tuệ's Math Race", 'Tuệ': "Tuệ's", 'đua xe': 'Math', 'toán học': 'Race', 'Nhạc': 'Music', 'Đọc': 'Voice', 'Dừng': 'Pause',
'Lái xe vào làn có đáp án đúng. Ăn sao để thêm điểm. Sai 3 lần là hết lượt.': 'Steer into the lane with the right answer. Grab stars for extra points. Three mistakes and the race is over.',
'Dễ': 'Easy', 'Vừa': 'Medium', 'Khó': 'Hard', 'Cộng trừ trong phạm vi 20': 'Add and subtract up to 20', 'Phạm vi 100, không nhớ': 'Up to 100, no carrying', 'Phạm vi 100, có nhớ': 'Up to 100, with carrying',
'Bấm phím mũi tên trái phải, hoặc chạm nửa trái, nửa phải màn hình': 'Use the left and right arrow keys, or tap the left or right half of the screen',
'Về đích!': 'Finished!', 'Kỷ lục mới!': 'New record!', 'điểm': 'points', 'câu đúng': 'correct', 'kỷ lục': 'best', 'Chơi lại': 'Play again', 'Đổi mức độ': 'Change level', 'Tạm dừng': 'Paused', 'Chơi tiếp': 'Resume', 'Sang trái': 'Go left', 'Sang phải': 'Go right',
'Máy này chưa có giọng đọc tiếng Việt nên game không đọc to câu chữ, nhạc và tiếng động vẫn có.': 'This device has no English voice, so questions are not read aloud. Music and sounds still work.',
'Giỏi quá!': 'Great job!', 'Đúng rồi!': "That's right!", 'Tuyệt vời!': 'Wonderful!', 'Siêu quá!': 'Super!', 'Chính xác!': 'Exactly!', 'Tăng tốc!': 'Speed up!', 'Chưa đúng rồi': 'Not quite', 'Các câu cần ôn lại:': 'Practise these again:', 'Không sai câu nào. Quá giỏi!': 'No mistakes at all. Brilliant!',
'CHỌN LÀN ĐÚNG': 'PICK THE RIGHT LANE', 'Chuẩn bị nhé!': 'Get ready!' }, p: [
[/^(\d+) điểm$/, m => m[1] + ' pts'], [/^Chuỗi đúng x(\d+)$/, m => 'Streak x' + m[1]], [/^Tuệ được (\d+) điểm$/, m => 'Tuệ scored ' + m[1] + ' points'],
[/^(\d+) (cộng|trừ) (\d+) bằng mấy$/, m => `What is ${m[1]} ${m[2] === 'cộng' ? 'plus' : 'minus'} ${m[3]}?`], [/^Chưa đúng\. (\d+) (cộng|trừ) (\d+) bằng (\d+)$/, m => `Not quite. ${m[1]} ${m[2] === 'cộng' ? 'plus' : 'minus'} ${m[3]} is ${m[4]}`] ] };
