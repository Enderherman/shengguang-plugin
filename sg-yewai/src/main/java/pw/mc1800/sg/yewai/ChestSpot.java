package pw.mc1800.sg.yewai;

import org.bukkit.Material;
import org.bukkit.Tag;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.block.data.type.Door;
import org.bukkit.util.BoundingBox;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import java.util.Set;

/** 给没有箱子的建筑找一格放宝箱：人走得到、不堵路，最好有顶、靠墙。 */
final class ChestSpot {

    private static final BlockFace[] SIDES = {BlockFace.NORTH, BlockFace.SOUTH, BlockFace.WEST, BlockFace.EAST};

    private ChestSpot() {
    }

    /** 建筑范围里能站人的格子连成片，取最大的一片（封死的夹层、小台子不会选到），在里面挑最合适的一格；没有返回 null。 */
    static Block find(World w, BoundingBox box, Random rnd) {
        Set<Block> stand = new HashSet<>();
        for (int x = (int) Math.floor(box.getMinX()); x <= box.getMaxX(); x++) {
            for (int z = (int) Math.floor(box.getMinZ()); z <= box.getMaxZ(); z++) {
                for (int y = (int) Math.floor(box.getMinY()) + 1; y <= box.getMaxY(); y++) {
                    Block b = w.getBlockAt(x, y, z);
                    if (pass(b) && pass(b.getRelative(BlockFace.UP)) && b.getRelative(BlockFace.DOWN).isSolid()) {
                        stand.add(b);
                    }
                }
            }
        }
        List<Block> area = List.of();
        Set<Block> left = new HashSet<>(stand);
        for (Block s : stand) {
            if (left.contains(s)) {
                List<Block> part = flood(s, left);
                area = part.size() > area.size() ? part : area;
            }
        }
        Block best = null;
        double bestScore = -1;
        for (Block b : area) {
            double score = score(b, stand);
            if (score < 0) {
                continue;
            }
            score += rnd.nextDouble();
            if (score > bestScore) {
                best = b;
                bestScore = score;
            }
        }
        return best;
    }

    /** 箱子正面朝向空着的一边。 */
    static BlockFace open(Block b) {
        for (BlockFace f : SIDES) {
            if (b.getRelative(f).isPassable() && !b.getRelative(f.getOppositeFace()).isPassable()) {
                return f;
            }
        }
        for (BlockFace f : SIDES) {
            if (b.getRelative(f).isPassable()) {
                return f;
            }
        }
        return BlockFace.NORTH;
    }

    private static List<Block> flood(Block from, Set<Block> left) {
        List<Block> out = new ArrayList<>();
        ArrayDeque<Block> todo = new ArrayDeque<>(List.of(from));
        left.remove(from);
        while (!todo.isEmpty()) {
            Block b = todo.poll();
            out.add(b);
            for (BlockFace f : SIDES) {
                for (int dy = -1; dy <= 1; dy++) {
                    Block n = b.getRelative(f).getRelative(0, dy, 0);
                    if (left.remove(n)) {
                        todo.add(n);
                    }
                }
            }
        }
        return out;
    }

    /** 能放箱子的格子给个分，不能放给 -1：脚下要是整块，格子里没有要紧的东西，上面要空（箱子才打得开），旁边不能是门。 */
    private static double score(Block b, Set<Block> stand) {
        Block floor = b.getRelative(BlockFace.DOWN);
        // 薄雪、矮草可以直接换成箱子；沙子当地板时下面得有东西托着
        if (!b.isReplaceable() || !b.getRelative(BlockFace.UP).getType().isAir() || !floor.getType().isOccluding()
                || floor.getType().hasGravity() && !floor.getRelative(BlockFace.DOWN).isSolid()) {
            return -1;
        }
        int walls = 0;
        int free = 0;
        for (BlockFace f : SIDES) {
            Block n = b.getRelative(f);
            if (n.getBlockData() instanceof Door || Tag.CLIMBABLE.isTagged(n.getType())) {
                return -1;
            }
            walls += n.getType().isOccluding() ? 1 : 0;
            free += stand.contains(n) ? 1 : 0;
        }
        if (free == 0) {
            return -1;
        }
        boolean corridor = b.getRelative(BlockFace.NORTH).getType().isOccluding() && b.getRelative(BlockFace.SOUTH).getType().isOccluding()
                || b.getRelative(BlockFace.WEST).getType().isOccluding() && b.getRelative(BlockFace.EAST).getType().isOccluding();
        boolean roof = false;
        for (int i = 2; i <= 12 && !roof; i++) {
            Material m = b.getRelative(0, i, 0).getType();
            roof = m.isSolid() && !Tag.LEAVES.isTagged(m);
        }
        return (roof ? 4 : 0) + (corridor && free < 3 ? 0 : Math.min(walls, 2) * 2);
    }

    /** 人能待的格子：没有碰撞、不是液体和火。门算能过。 */
    private static boolean pass(Block b) {
        Material m = b.getType();
        return (b.isPassable() || Tag.DOORS.isTagged(m)) && !b.isLiquid() && !Tag.FIRE.isTagged(m) && m != Material.COBWEB;
    }
}
